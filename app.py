import os
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Pro AI Studio (USA Edition)</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
        body { background-color: #0f1012; color: #e3e3e3; display: flex; flex-direction: column; height: 100dvh; overflow: hidden; }
        header { background-color: #18191c; padding: 12px 16px; border-bottom: 1px solid #2c2e33; display: flex; justify-content: space-between; align-items: center; }
        .brand { font-size: 17px; font-weight: 700; color: #a8c7fa; display: flex; align-items: center; gap: 6px; }
        .badge { background: #1e3a5f; color: #7cc4fa; font-size: 11px; padding: 2px 6px; border-radius: 4px; }
        .header-btns { display: flex; gap: 8px; }
        .btn-small { background: #282a2f; color: #e3e3e3; border: 1px solid #3c4043; padding: 6px 10px; border-radius: 6px; cursor: pointer; font-size: 12px; }
        
        .quick-prompts { background: #141518; padding: 8px 12px; display: flex; gap: 8px; overflow-x: auto; border-bottom: 1px solid #24262b; scrollbar-width: none; }
        .quick-prompts::-webkit-scrollbar { display: none; }
        .chip { background: #222429; color: #c4c7c5; border: 1px solid #37393e; padding: 6px 12px; border-radius: 16px; font-size: 12px; white-space: nowrap; cursor: pointer; }
        .chip:hover { background: #2f3239; color: #fff; }

        #chat-box { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 16px; max-width: 850px; width: 100%; margin: 0 auto; }
        .msg-wrapper { display: flex; flex-direction: column; max-width: 92%; }
        .user-wrap { align-self: flex-end; }
        .bot-wrap { align-self: flex-start; width: 100%; }
        
        .msg { padding: 14px 16px; border-radius: 14px; line-height: 1.65; white-space: pre-wrap; word-wrap: break-word; font-size: 15px; }
        .user { background-color: #262930; color: #fff; border-bottom-right-radius: 3px; }
        .bot { background-color: #18191c; border: 1px solid #2c2e33; border-bottom-left-radius: 3px; }
        
        .copy-btn { align-self: flex-start; margin-top: 6px; background: #222429; color: #a8c7fa; border: 1px solid #37393e; padding: 5px 12px; border-radius: 6px; font-size: 12px; cursor: pointer; }
        
        .input-area { background-color: #18191c; padding: 10px 12px; border-top: 1px solid #2c2e33; }
        .input-container { display: flex; gap: 8px; max-width: 850px; width: 100%; margin: 0 auto; align-items: flex-end; }
        textarea { flex: 1; background: #24262b; color: #fff; border: 1px solid #3c4043; border-radius: 18px; padding: 11px 15px; resize: none; height: 46px; max-height: 120px; font-size: 15px; outline: none; line-height: 1.4; }
        button.icon-btn { background: #24262b; color: #e3e3e3; border: 1px solid #3c4043; border-radius: 50%; width: 46px; height: 46px; cursor: pointer; font-size: 18px; flex-shrink: 0; }
        button.icon-btn.recording { background: #d93025; color: white; border-color: #d93025; }
        button.send-btn { background: #a8c7fa; color: #062e6f; border: none; border-radius: 50%; width: 46px; height: 46px; cursor: pointer; font-size: 18px; font-weight: bold; flex-shrink: 0; }
    </style>
</head>
<body>
    <header>
        <div class="brand">🚀 Pro AI <span class="badge">USA Studio</span></div>
        <div class="header-btns">
            <button class="btn-small" onclick="clearChat()">+ New Chat</button>
        </div>
    </header>

    <div class="quick-prompts">
        <div class="chip" onclick="usePreset('Search live USA trends right now and find 5 zero-competition YouTube niches for 20-30 min documentary videos with high RPM.')">🔥 USA Zero-Comp Niches</div>
        <div class="chip" onclick="usePreset('Research real declassified or historical intelligence operations and write a gripping 15-minute CIA secret mission script in the literary style of Tom Clancy & John le Carre, including Unreal Engine 5 & iClone scene prompts.')">🕵️ CIA Mission Script + UE5</div>
        <div class="chip" onclick="usePreset('Research a real, brutal insect battle in nature from scientific sources and write a suspenseful 10-minute David Attenborough style narration script with Unreal Engine 5 macro visual prompts.')">🪲 Insect World + UE5</div>
        <div class="chip" onclick="usePreset('Search trending USA YouTube Shorts topics right now with low competition and write 3 viral human-sounding scripts with GTA 6 / UE5 visual hooks.')">⚡ USA Viral Shorts</div>
    </div>

    <div id="chat-box">
        <div class="msg-wrapper bot-wrap">
            <div class="msg bot">আসসালামু আলাইকুম! আপনার **Pro AI (USA Studio Edition)** এখন লাইভ গুগল সার্চ, বিশ্বমানের সাহিত্যিক স্টাইল এবং Unreal Engine 5 / iClone / GTA 6 প্রম্পট ইঞ্জিনসহ প্রস্তুত। উপরের কুইক বাটনে ট্যাপ করুন অথবা আপনার টপিক লিখুন!</div>
        </div>
    </div>

    <div class="input-area">
        <div class="input-container">
            <button id="mic-btn" class="icon-btn" onclick="toggleMic()" title="Voice Input">🎤</button>
            <textarea id="user-input" placeholder="টপিক লিখুন বা ভয়েস দিন..." onkeydown="if(event.key==='Enter' && !event.shiftKey){event.preventDefault(); sendMessage();}"></textarea>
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
            recognition.continuous = false;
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

        function usePreset(text) {
            const input = document.getElementById('user-input');
            input.value = text;
            input.focus();
        }

        function appendMessage(text, sender) {
            const box = document.getElementById('chat-box');
            const wrapper = document.createElement('div');
            wrapper.className = 'msg-wrapper ' + (sender === 'user' ? 'user-wrap' : 'bot-wrap');

            const div = document.createElement('div');
            div.className = 'msg ' + sender;
            div.textContent = text;
            wrapper.appendChild(div);

            if (sender === 'bot') {
                const copyBtn = document.createElement('button');
                copyBtn.className = 'copy-btn';
                copyBtn.textContent = '📋 Copy Text';
                copyBtn.onclick = () => {
                    navigator.clipboard.writeText(div.textContent);
                    copyBtn.textContent = '✅ Copied!';
                    setTimeout(() => copyBtn.textContent = '📋 Copy Text', 2000);
                };
                wrapper.appendChild(copyBtn);
            }

            box.appendChild(wrapper);
            box.scrollTop = box.scrollHeight;
            return div;
        }

        function clearChat() {
            chatHistory = [];
            document.getElementById('chat-box').innerHTML = '<div class="msg-wrapper bot-wrap"><div class="msg bot">নতুন চ্যাট শুরু হয়েছে। ইউএসএ মার্কেটের কোন নিশ বা স্ক্রিপ্ট নিয়ে কাজ করবেন?</div></div>';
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
            const loadingDiv = appendMessage('🔍 লাইভ ওয়েব রিসার্চ ও বিশ্বমানের স্ক্রিপ্ট তৈরি হচ্ছে...', 'bot');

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
                loadingDiv.textContent = 'সার্ভার রেসপন্স করতে দেরি করছে। অনুগ্রহ করে Render-এ Start Command: gunicorn --timeout 120 app:app সেট করে আবার চেষ্টা করুন।';
            } finally {
                isSending = false;
            }
        }
