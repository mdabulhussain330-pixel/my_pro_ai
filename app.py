import os
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Render-এর Environment Variable থেকে API Key নেবে
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="bn">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pro AI Assistant</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        body { background-color: #131314; color: #e3e3e3; display: flex; flex-direction: column; height: 100vh; }
        header { background-color: #1e1f20; padding: 15px 20px; text-align: center; font-size: 18px; font-weight: bold; border-bottom: 1px solid #333; display: flex; justify-content: space-between; align-items: center; }
        .clear-btn { background: #333; color: #fff; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; font-size: 13px; }
        #chat-box { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 15px; max-width: 800px; width: 100%; margin: 0 auto; }
        .msg { padding: 12px 16px; border-radius: 12px; max-width: 85%; line-height: 1.6; white-space: pre-wrap; word-wrap: break-word; font-size: 15px; }
        .user { background-color: #2b2d30; align-self: flex-end; color: #fff; border-bottom-right-radius: 2px; }
        .bot { background-color: #1e1f20; align-self: flex-start; border: 1px solid #333; border-bottom-left-radius: 2px; }
        .input-area { background-color: #1e1f20; padding: 12px; border-top: 1px solid #333; display: flex; justify-content: center; }
        .input-container { display: flex; gap: 8px; max-width: 800px; width: 100%; align-items: center; }
        textarea { flex: 1; background: #2b2d30; color: #fff; border: 1px solid #444; border-radius: 20px; padding: 12px 16px; resize: none; height: 48px; font-size: 15px; outline: none; }
        button.icon-btn { background: #2b2d30; color: #e3e3e3; border: 1px solid #444; border-radius: 50%; width: 46px; height: 46px; cursor: pointer; font-size: 18px; display: flex; align-items: center; justify-content: center; }
        button.icon-btn.recording { background: #d93025; color: white; border-color: #d93025; }
        button.send-btn { background: #a8c7fa; color: #062e6f; border: none; border-radius: 50%; width: 46px; height: 46px; cursor: pointer; font-size: 18px; font-weight: bold; }
    </style>
</head>
<body>
    <header>
        <span>🚀 Pro AI</span>
        <button class="clear-btn" onclick="clearChat()">New Chat</button>
    </header>
    <div id="chat-box">
        <div class="msg bot">আসসালামু আলাইকুম! আমি আপনার পার্সোনাল Pro AI। ইউটিউব স্ক্রিপ্ট, রিসার্চ বা যেকোনো প্রশ্ন করতে পারেন।</div>
    </div>
    <div class="input-area">
        <div class="input-container">
            <button id="mic-btn" class="icon-btn" onclick="toggleMic()" title="Voice Input">🎤</button>
            <textarea id="user-input" placeholder="এখানে লিখুন..." onkeydown="if(event.key==='Enter' && !event.shiftKey){event.preventDefault(); sendMessage();}"></textarea>
            <button class="send-btn" onclick="sendMessage()">➤</button>
        </div>
    </div>

    <script>
        let chatHistory = [];
        let isSending = false;
        let recognition = null;
        let isRecording = false;

        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.lang = 'bn-BD';
            recognition.continuous = false; // একবার কথা বললেই অটো বন্ধ হবে
            recognition.interimResults = false;

            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                const input = document.getElementById('user-input');
                input.value += (input.value ? ' ' : '') + transcript;
            };

            recognition.onend = () => {
                isRecording = false;
                document.getElementById('mic-btn').classList.remove('recording');
            };
        }

        function toggleMic() {
            if (!recognition) { alert("আপনার ব্রাউজারে ভয়েস ইনপুট সাপোর্ট করছে না।"); return; }
            if (isRecording) {
                recognition.stop();
            } else {
                isRecording = true;
                document.getElementById('mic-btn').classList.add('recording');
                recognition.start();
            }
        }

        function appendMessage(text, sender) {
            const box = document.getElementById('chat-box');
            const div = document.createElement('div');
            div.className = 'msg ' + sender;
            div.textContent = text;
            box.appendChild(div);
            box.scrollTop = box.scrollHeight;
            return div;
        }

        function clearChat() {
            chatHistory = [];
            document.getElementById('chat-box').innerHTML = '<div class="msg bot">নতুন চ্যাট শুরু হয়েছে। কীভাবে সাহায্য করতে পারি?</div>';
        }

        async function sendMessage() {
            if (isSending) return;
            const input = document.getElementById('user-input');
            const text = input.value.trim();
            if (!text) return;

            if (isRecording && recognition) recognition.stop();
            input.value = '';
            isSending = true;

            appendMessage(text, 'user');
            const loadingDiv = appendMessage('ভাবছি...', 'bot');

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: text, history: chatHistory })
                });
                const data = await res.json();
                loadingDiv.textContent = data.reply;
                if (data.status === 'ok') {
                    chatHistory.push({ role: 'user', parts: [{ text: text }] });
                    chatHistory.push({ role: 'model', parts: [{ text: data.reply }] });
                }
            } catch (err) {
                loadingDiv.textContent = 'নেটওয়ার্ক এরর! আবার চেষ্টা করুন।';
            } finally {
                isSending = false;
            }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/chat", methods=["POST"])
def chat():
    if not GEMINI_API_KEY:
        return jsonify({"status": "error", "reply": "Error: Render-এ GEMINI_API_KEY সেট করা হয়নি!"})

    data = request.json
    user_msg = data.get("message", "")
    history = data.get("history", [])

    # প্রো-লেভেল সিস্টেম নির্দেশনা (হিউম্যান টাচ ও ডিপ রিসার্চ)
    system_instruction = (
        "You are an expert AI assistant and scriptwriter. Write deeply researched, natural, "
        "and human-like responses without robotic patterns. Respond in the same language as the user."
    )

    contents = history + [{"role": "user", "parts": [{"text": user_msg}]}]
    
    url = f"https://googleapis.com{GEMINI_API_KEY}"
    payload = {
        "system_instruction": {"parts": [{"text": system_instruction}]},
        "contents": contents
    }

    try:
        response = requests.post(url, json=payload, timeout=60)
        res_json = response.json()
        if "candidates" in res_json:
            reply = res_json["candidates"][0]["content"]["parts"][0]["text"]
            return jsonify({"status": "ok", "reply": reply})
        else:
            err_msg = res_json.get("error", {}).get("message", "Unknown API Error")
            return jsonify({"status": "error", "reply": f"API Error: {err_msg}"})
    except Exception as e:
        return jsonify({"status": "error", "reply": f"Server Error: {str(e)}"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
