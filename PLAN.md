# US Visa Slot Monitor — Project Plan

## Goal
Monitor one or more Telegram groups (as a read-only member) for US visa appointment slot availability. When a legitimate slot is detected — via text or screenshot — send an immediate alert to the user.

---

## High-Level Architecture

```
[Telegram Group(s)]
        │  (real-time messages via MTProto)
        ▼
┌─────────────────────┐
│  Module 1           │  Telegram Listener
│  telethon client    │  Connects as your account, listens for new messages
└────────┬────────────┘
         │
         ├──── text message ────────────────────────────────┐
         │                                                   ▼
         │                                       ┌─────────────────────┐
         │                                       │  Module 2           │
         │                                       │  Text Parser        │
         │                                       │  keyword + regex    │
         │                                       └────────┬────────────┘
         │                                                │
         └──── image / screenshot ──────────────────────┐ │
                                                         ▼ │
                                             ┌─────────────────────┐
                                             │  Module 3           │
                                             │  OCR Parser         │
                                             │  pytesseract        │
                                             └────────┬────────────┘
                                                      │
                                         (extracted text from image)
                                                      │
                                          ┌───────────┴────────────┐
                                          ▼                        ▼
                              ┌─────────────────────┐             │
                              │  Module 4           │             │
                              │  Slot Validator     │◄────────────┘
                              │  scoring / filters  │
                              └────────┬────────────┘
                                       │
                                  valid slot?
                                       │
                                       ▼
                              ┌─────────────────────┐
                              │  Module 5           │
                              │  Alert System       │
                              │  Telegram bot / SMS │
                              └─────────────────────┘
```

---

## Module Breakdown

### Module 1 — Telegram Listener
**Purpose:** Connect to Telegram as your account and stream incoming messages from target groups.

**Key responsibilities:**
- Authenticate with Telegram using API ID + API Hash (from my.telegram.org)
- Maintain a persistent session (so you don't re-login every run)
- Listen to one or more groups you are already a member of
- Route each incoming event to the correct parser (text vs image)
- Handle reconnections and errors gracefully

**Libraries:** `telethon`

**Inputs:** `API_ID`, `API_HASH`, list of group usernames/links  
**Outputs:** Raw message text or raw image bytes, passed to Module 2/3

---

### Module 2 — Text Parser
**Purpose:** Scan text messages for visa slot signals.

**Key responsibilities:**
- Keyword matching (e.g., "slot available", "appointment open", "book now")
- Regex patterns for dates (e.g., `15 April 2026`, `04/15/2026`)
- Consulate/city name detection (Mumbai, Delhi, Chennai, Hyderabad, etc.)
- Scoring: how many signals are present in the message?
- Return a structured result: `{is_slot: bool, score: int, matched_keywords: list}`

**Libraries:** `re` (stdlib)

**Inputs:** Raw message string  
**Outputs:** Parsed result dict → passed to Module 4

---

### Module 3 — OCR Parser
**Purpose:** Extract text from screenshots posted in the group and treat the result as a text message.

**Key responsibilities:**
- Download the image from Telegram
- Pre-process the image (grayscale, contrast boost) for better OCR accuracy
- Run OCR via pytesseract
- Pass extracted text to Module 2 (text parser) for analysis
- Optionally save the image locally for manual review

**Libraries:** `pytesseract`, `Pillow`  
**System dependency:** `tesseract-ocr` binary

**Inputs:** Raw image bytes from Telegram  
**Outputs:** Extracted text string → fed into Module 2

---

### Module 4 — Slot Validator
**Purpose:** Reduce false positives. Decide whether a parsed result is a genuine slot alert worth sending.

**Key responsibilities:**
- Require a minimum score threshold (e.g., at least 2 strong signals)
- Blacklist filter: skip messages that match known noise patterns (e.g., "no slots", "all booked", "slot expired")
- Deduplication: don't alert for the same slot twice within a cooldown window
- Log every candidate (valid or not) for later review and tuning

**Libraries:** `re`, `datetime`, stdlib only

**Inputs:** Parsed result dict from Module 2  
**Outputs:** `True/False` — whether to fire an alert

---

### Module 5 — Alert System
**Purpose:** Notify you immediately when a valid slot is detected.

**Key responsibilities:**
- Primary: Send a Telegram message to yourself via a bot (fastest, free)
- Secondary (optional): Send an SMS via Twilio, or an email
- Include context in the alert: source group, message text, timestamp, matched keywords
- If the source was an image, attach the image to the alert

**Libraries:** `httpx` or `python-telegram-bot`, optionally `twilio`

**Inputs:** Validated slot data (text + metadata + optional image)  
**Outputs:** Alert delivered to user

---

## Project Structure

```
visa-slot-monitor/
├── main.py                  # Entry point — wires all modules together
├── config.py                # API keys, group list, thresholds (loaded from .env)
├── modules/
│   ├── listener.py          # Module 1 — Telegram Listener
│   ├── text_parser.py       # Module 2 — Text Parser
│   ├── ocr_parser.py        # Module 3 — OCR Parser
│   ├── validator.py         # Module 4 — Slot Validator
│   └── alerter.py           # Module 5 — Alert System
├── data/
│   └── captured_images/     # Saved screenshots for manual review
├── logs/
│   └── candidates.log       # Every message that passed Module 2
├── .env                     # Secrets (never commit this)
├── requirements.txt
└── PLAN.md                  # This file
```

---

## Setup Checklist (One-Time)

1. **Telegram API credentials**
   - Go to https://my.telegram.org
   - Log in → "API development tools"
   - Create an app → copy `API_ID` and `API_HASH`

2. **Create your alert bot**
   - Open Telegram → search `@BotFather`
   - `/newbot` → follow prompts → copy the `BOT_TOKEN`
   - Send any message to your new bot
   - Get your `CHAT_ID` by visiting:  
     `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates`

3. **Join the target group(s)**
   - Join manually from your Telegram app — the script reads as your account

4. **Install dependencies**
   ```bash
   pip install telethon pytesseract pillow httpx python-dotenv
   sudo apt install tesseract-ocr   # Linux
   ```

5. **Create `.env` file**
   ```
   TG_API_ID=your_api_id
   TG_API_HASH=your_api_hash
   TG_BOT_TOKEN=your_bot_token
   TG_ALERT_CHAT_ID=your_chat_id
   TARGET_GROUPS=groupusername1,groupusername2
   ```

---

## Development Order (Recommended)

| Step | Module | Why first |
|------|--------|-----------|
| 1 | Module 1 — Listener | Everything depends on receiving messages |
| 2 | Module 2 — Text Parser | Easier to test with sample strings, no dependencies |
| 3 | Module 5 — Alerter | Lets you validate the pipeline end-to-end early |
| 4 | Module 4 — Validator | Reduces noise once you see real data |
| 5 | Module 3 — OCR Parser | Adds image support once text pipeline is stable |

---

## Key Decisions / Trade-offs

| Decision | Choice | Reason |
|----------|--------|--------|
| Telegram access method | Telethon (MTProto user API) | Works as a regular member, no admin rights needed |
| OCR engine | pytesseract (local) | Free, offline, no API quota |
| Alert channel | Telegram bot → yourself | Zero latency, no extra app needed |
| Session persistence | Telethon `.session` file | Avoids re-authentication on every restart |
| Config management | `.env` + `python-dotenv` | Keeps secrets out of code |

---

## Notes & Limitations

- **Telegram ToS:** Using the user API (MTProto) for personal automation is generally tolerated but not officially endorsed. Don't use it to spam or mass-scrape.
- **OCR accuracy:** Screenshots with small fonts or low contrast may not OCR well. Image pre-processing in Module 3 mitigates this.
- **False positives:** Module 4 scoring needs tuning based on real group data. Start conservative.
- **Rate limits:** Telegram may throttle accounts that make excessive API calls. The listener is event-driven (not polling), so this is not a concern in normal operation.
