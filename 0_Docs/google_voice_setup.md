# Google Voice Setup — Safe Telegram Account for Automation

## Why a Separate Number?

Using your personal Telegram account for automated monitoring carries risk:
- Telegram may flag or ban accounts exhibiting bot-like behaviour
- A separate account isolates your personal account from any risk

Google Voice provides a free US number that works for Telegram OTP verification.

---

## Requirements

- A Google account (gmail.com)
- An existing US phone number for one-time verification (your real mobile)

---

## Steps

### 1. Get a Google Voice Number

1. Go to **voice.google.com**
2. Sign in with your Google account
3. Click **"Get started"**
4. Search for an available number by area code or city
5. Select a number you like
6. Verify your existing US phone number (one-time only — Google uses this to prevent abuse)
7. Your Google Voice number is now active

### 2. Register a New Telegram Account

1. Open Telegram → "Start messaging"
2. Enter your Google Voice number as the phone number
3. Telegram sends an OTP — it will arrive as an SMS in your **Google Voice inbox** (voice.google.com or the Google Voice app)
4. Enter the OTP to complete registration

### 3. Get API Credentials for This Account

1. Go to **https://my.telegram.org** and log in with the Google Voice number
2. Click **"API development tools"**
3. Create a new app → copy `API_ID` and `API_HASH`
4. Paste these into your `.env` file in `M1_TelegramListener/`

### 4. Join Target Groups

- From the new Telegram account, manually join the visa slot groups you want to monitor
- The listener script reads messages as this account, so it only sees groups this account is a member of

---

## Risk Comparison

| Scenario | Personal Account | Google Voice Account |
|----------|-----------------|---------------------|
| Telegram bans the number | Your main account is gone | Disposable — create a new GV number |
| Session revoked | Must re-auth your personal account | Re-auth the GV account |
| Account flagged | Affects your personal chats | Isolated |

---

## Caveat

Google Voice is **US-only** and requires a US-based Google account.  
If your Google account is region-restricted, alternatives include:
- **TextNow** (free US number, no US account needed)
- **MySudo** (paid, more private)
