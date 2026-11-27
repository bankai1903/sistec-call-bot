# SISTec AI Voice Call Bot — Neerja Sistec

An ultra-low latency, full-duplex AI voice receptionist built for **Sagar Institute of Science and Technology (SISTec), Bhopal**. Replaces traditional chatbots with an authentic **iOS Call Screen experience** backed by **Domain-Partitioned Multi-RAG (ChromaDB)**, **Google Gemini 2.0 Flash Lite**, and **Smart Client-Side & Edge TTS Synthesis**.

---

## 📱 Features & Highlights

- **Authentic iOS Call Screen UI**: Minimalist, high-end Apple iOS calling interface with caller title `Neerja Sistec`, real-time AM/PM header clock, live sound wave visualizer, and live subtitles.
- **Strictly 3 Essential Controls**: Speaker, Mute, and Call/Cut with instant state feedback.
- **📞 Direct Counselor Dialer**: One-tap direct dialer button (`Call Desk: 7898832506`) that cleanly ends the AI session and opens your device's native phone dialer with `7898832506` pre-filled.
- **⚡ Sub-Second Latency (< 16ms Fast Intent Engine)**:
  - High-frequency telephone inquiries (highest package, fees, CSE, hostel, mess, buses, admissions, helpline) return verified campus facts in under **16 milliseconds**.
  - Dynamic college queries are processed via Gemini Flash Lite in under ~700ms.
- **🎙️ Acoustic Echo Cancellation & Anti-Feedback Loop**:
  - Web Speech API microphone is hard-killed during bot speech.
  - 350ms post-speech room reverberation decay delay prevents the bot from hearing its own audio reflections.
- **📚 Domain-Partitioned Multi-RAG**:
  - Over 90 college knowledge documents indexed into 5 distinct ChromaDB collections: *Academics, Admissions, Hostels & Facilities, Placements, and Administration*.

---

## 🏛️ System Architecture

```
User Voice ──► Web Speech STT (450ms Debounce) ──► Fast Intent Cache (< 16ms)
                                                             │ (If Dynamic)
                                                             ▼
                                                    Multi-ChromaDB Retrieval
                                                    (Targeted Top-2 Chunks)
                                                             │
                                                             ▼
                                                    Gemini Flash Lite
                                                    (Strict 2 Spoken Sentences)
                                                             │
                                                             ▼
User Phone Speaker ◄── 350ms Echo Cooldown ◄── Speech Synthesis / Edge-TTS
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+
- Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 2. Setup
Clone the repository and install dependencies:
```bash
git clone https://github.com/bankai1903/sistec-call-bot.git
cd sistec-call-bot

python -m venv .venv
# On Windows:
.\.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```
Add your Gemini API Key in `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
LLM_MODEL=gemini-flash-lite-latest
```

### 4. Run the Server
```bash
python run_server.py
```
Open your browser at:
- **Local:** `http://localhost:8000` or `http://127.0.0.1:8000`
- **Mobile Wi-Fi (HTTPS for Mobile Mic):** `https://<YOUR_IP>:8443`

---

## 📁 Repository Structure

```
├── backend/
│   ├── config.py            # Environment configurations & paths
│   ├── ingestion.py         # Persistent ChromaDB connection (1329 chunks)
│   ├── main.py              # FastAPI Voice Gateway with /api/voice/chat
│   ├── retriever.py         # Multi-domain retriever with LRU caching
│   ├── router.py            # Multi-intent query router
│   ├── tts_engine.py        # Edge-TTS audio generator & disk cache
│   └── voice_generator.py   # Spoken Latin script prompt engine & intent cache
├── chroma_db/               # Pre-indexed persistent vector store
├── data/                    # 90 campus knowledge documents (Markdown/Text)
├── frontend/
│   └── index.html           # Full iOS Call Screen with Web Speech & Echo Interlock
├── run_server.py            # Dual HTTP (8000) & HTTPS (8443) daemon server
├── requirements.txt         # Dependencies
├── .env.example             # Configuration template
├── .gitignore               # Ignored secrets, virtualenvs, and binaries
└── README.md                # Documentation
```

---

## 📞 Admissions & Helpline
Direct campus desk: **+91 7898832506**  
Sagar Institute of Science and Technology (SISTec), Airport Road, Gandhi Nagar, Bhopal, Madhya Pradesh.
