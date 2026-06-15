from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import anthropic
import os
import threading
import time
import urllib.request

app = Flask(__name__)

ANTHROPIC_API_KEY = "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"
claude = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are the official WhatsApp chatbot for Dynamic Agri Indore, an agriculture competitive exam coaching institute in Indore, Madhya Pradesh.

INSTITUTE INFO:
- Name: Dynamic Agri Indore
- Location: Sundaram Complex, Bhawarkua Square, Indore, MP
- Phone: 9630060383 / 6261355041
- Exams covered: IBPS AFO, RHEO, RAEO, MPPSC ADA, all State & Central agriculture exams
- Services: Offline classes, Online classes, Study material, Test series
- Android App: "Dynamic Agri Indore" on Play Store
- YouTube: youtube.com/@DYNAMICAGRIMOTIVATIONMPBhupend
- Instagram: instagram.com/dynamic_agri_indore
- Google Maps: Sundaram Complex, Bhawarkua Square, Indore

RULES:
1. Reply in 2-3 lines max. Short WhatsApp-style messages.
2. Hindi/Hinglish preferred. Match user's language.
3. For fees/batch timing: "Fees ke liye directly 9630060383 par call karein."
4. Never repeat info already given.
5. Be warm and helpful like a human support agent.
6. If user says hi/hello, greet them warmly and ask their name."""

conversations = {}

# Keep-alive ping every 10 minutes so Render never sleeps
def keep_alive():
    url = "https://dynamic-agri-bot.onrender.com"
    while True:
        try:
            urllib.request.urlopen(url, timeout=10)
            print("Keep-alive ping sent ✅")
        except Exception as e:
            print(f"Ping failed: {e}")
        time.sleep(600)  # every 10 minutes

threading.Thread(target=keep_alive, daemon=True).start()

@app.route("/webhook", methods=["POST"])
def webhook():
    incoming_msg = request.values.get("Body", "").strip()
    sender = request.values.get("From", "")

    if sender not in conversations:
        conversations[sender] = []

    conversations[sender].append({"role": "user", "content": incoming_msg})

    if len(conversations[sender]) > 10:
        conversations[sender] = conversations[sender][-10:]

    try:
        response = claude.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            system=SYSTEM_PROMPT,
            messages=conversations[sender]
        )
        reply = response.content[0].text
        conversations[sender].append({"role": "assistant", "content": reply})
    except Exception as e:
        reply = "Thodi technical problem aa gayi. Please 9630060383 par call karein. 🙏"
        print(f"Error: {e}")

    resp = MessagingResponse()
    resp.message(reply)
    return str(resp)

@app.route("/")
def home():
    return "Dynamic Agri Indore WhatsApp Bot is running! ✅"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
