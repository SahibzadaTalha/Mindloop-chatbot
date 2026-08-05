from flask import Flask, request, jsonify, render_template
from google import genai
from dotenv import load_dotenv
import os
import uuid

load_dotenv()

app = Flask(__name__)
client = genai.Client()

# Ab hum multiple chats store karenge:
# { "chat-id": {"title": "...", "messages": [...]} }
conversations = {}

MAX_HISTORY_MESSAGES = 20


def trim_history(messages):
    while len(messages) > MAX_HISTORY_MESSAGES:
        messages.pop(0)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/new-chat", methods=["POST"])
def new_chat():
    chat_id = str(uuid.uuid4())
    conversations[chat_id] = {"title": "New Chat", "messages": []}
    return jsonify({"chat_id": chat_id})


@app.route("/api/chats", methods=["GET"])
def list_chats():
    chats = [
        {"chat_id": cid, "title": data["title"]}
        for cid, data in conversations.items()
        if data["messages"]  # sirf wo chats dikhao jinme koi message ho chuka ho
    ]
    chats.reverse()
    return jsonify({"chats": chats})

@app.route("/api/chats/<chat_id>/clear", methods=["POST"])
def clear_chat(chat_id):
    convo = conversations.get(chat_id)
    if not convo:
        return jsonify({"error": "Chat not found"}), 404
    convo["messages"].clear()
    convo["title"] = "New Chat"
    return jsonify({"status": "cleared"})

@app.route("/api/chats/<chat_id>", methods=["GET"])
def get_chat(chat_id):
    convo = conversations.get(chat_id)
    if not convo:
        return jsonify({"error": "Chat not found"}), 404

    messages = []
    for m in convo["messages"]:
        role = "user" if m["role"] == "user" else "ai"
        messages.append({"role": role, "text": m["parts"][0]["text"]})

    return jsonify({"chat_id": chat_id, "title": convo["title"], "messages": messages})


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    chat_id = data.get("chat_id")
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Message khali nahi ho sakta"}), 400

    if chat_id not in conversations:
        return jsonify({"error": "Invalid chat_id"}), 400

    convo = conversations[chat_id]
    messages = convo["messages"]

    if not messages:
        convo["title"] = user_message[:30]

    messages.append({"role": "user", "parts": [{"text": user_message}]})

    response = client.models.generate_content(
        model="gemini-flash-latest",
        contents=messages
    )
    ai_reply = response.text

    messages.append({"role": "model", "parts": [{"text": ai_reply}]})
    trim_history(messages)

    return jsonify({"reply": ai_reply, "history_length": len(messages)})


if __name__ == "__main__":
    app.run(debug=True, port=5000)