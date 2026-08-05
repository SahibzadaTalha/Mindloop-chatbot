const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chatLog = document.getElementById("chatLog");
const historyCount = document.getElementById("historyCount");
const chatTitle = document.getElementById("chatTitle");
const chatListEl = document.getElementById("chatList");
const newChatBtn = document.getElementById("newChatBtn");
const clearChatBtn = document.getElementById("clearChatBtn");

let currentChatId = null;

function addMessage(text, sender) {
  const div = document.createElement("div");
  div.className = "msg " + sender;
  div.textContent = text;
  chatLog.appendChild(div);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function loadChatList() {
  const res = await fetch("/api/chats");
  const data = await res.json();
  chatListEl.innerHTML = "";

  data.chats.forEach(chat => {
    const item = document.createElement("div");
    item.className = "chat-list-item";
    if (chat.chat_id === currentChatId) item.classList.add("active");
    item.textContent = chat.title;
    item.addEventListener("click", () => openChat(chat.chat_id));
    chatListEl.appendChild(item);
  });
}

async function openChat(chatId) {
  const res = await fetch(`/api/chats/${chatId}`);
  const data = await res.json();

  currentChatId = chatId;
  chatTitle.textContent = data.title;
  chatLog.innerHTML = "";
  data.messages.forEach(m => addMessage(m.text, m.role));
  historyCount.textContent = data.messages.length;

  loadChatList();
}

async function startNewChat() {
  const res = await fetch("/api/new-chat", { method: "POST" });
  const data = await res.json();

  currentChatId = data.chat_id;
  chatTitle.textContent = "New Chat";
  chatLog.innerHTML = "";
  historyCount.textContent = "0";

  loadChatList();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message || !currentChatId) return;

  addMessage(message, "user");
  input.value = "";

  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: message, chat_id: currentChatId })
  });

  const data = await response.json();

  if (data.error) {
    addMessage("Error: " + data.error, "ai");
  } else {
    addMessage(data.reply, "ai");
    historyCount.textContent = data.history_length;
    loadChatList();
  }
});

clearChatBtn.addEventListener("click", async () => {
  if (!currentChatId) return;
  await fetch(`/api/chats/${currentChatId}/clear`, { method: "POST" });
  chatLog.innerHTML = "";
  historyCount.textContent = "0";
  chatTitle.textContent = "New Chat";
  loadChatList();
});

newChatBtn.addEventListener("click", startNewChat);
window.addEventListener("DOMContentLoaded", startNewChat);