# MindLoop — Custom AI Chatbot with Memory

DecodeLabs Generative AI Training Kit — Project 1 (Batch 2026)

## About the Project
A web-based chatbot that connects to the Google Gemini API and remembers
previous messages during a live conversation. It also supports multiple
separate chats (like ChatGPT), each with its own saved history.

## Features
- Google Gemini API integration
- In-memory conversation history (each chat keeps its own memory)
- Multiple chats — start a new one or reopen a previous chat from the sidebar
- "Clear" button to reset the current chat
- Input validation (blocks empty messages before they reach the API)
- Sliding window: automatically trims older messages once the history grows too large, so the app never crashes from a context overflow

## Setup & Run

1. Install dependencies:
```bash
   pip install -r requirements.txt
```

2. Create a `.env` file in the project root with:

3. Run the app:
```bash
   python app.py
```

4. Open your browser at `http://localhost:5000`

## How It Works
- Each chat has its own message history list, stored in server memory
- On every new message, the *entire* history is sent to Gemini so it has full context of the conversation
- Once a chat exceeds 20 messages, the oldest ones are automatically dropped (FIFO) to keep the request size manageable

## Project Structure

mindloop-chatbot/
├── app.py # Flask backend + memory logic
├── requirements.txt
├── templates/
│ └── index.html # Chat UI markup
└── static/
├── style.css # Visual styling
├── script.js # Frontend logic (fetch calls, rendering)
├── favicon.svg
└── pattern-bg.svg

## Built With
Python, Flask, Google Gemini API, HTML, CSS, JavaScript