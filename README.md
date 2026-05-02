# 📊 Global Market Daily — Automated Report

Sends a daily AI-generated market report to your inbox every weekday at **8:00 AM SGT**,
powered by the Claude API and GitHub Actions. Zero ongoing cost for the infrastructure.

---

## What You'll Need

| Item | Where to get it | Cost |
|------|----------------|------|
| GitHub account | github.com | Free |
| Anthropic API key | platform.anthropic.com | ~$0.03–0.05/report |
| Gmail account | gmail.com | Free |
| Gmail App Password | Google Account settings | Free |

---

## Step-by-Step Setup

### Step 1 — Create a GitHub Repository

1. Go to **github.com** and sign in (or create a free account)
2. Click the **+** button → **New repository**
3. Name it: `market-daily`
4. Set it to **Private** (keeps your secrets safe)
5. Click **Create repository**

---

### Step 2 — Upload These Files

Upload the following files, keeping the folder structure exactly as shown:

```
market-daily/
├── .github/
│   └── workflows/
│       └── market-daily.yml      ← the scheduler
├── generate_report.py            ← calls Claude API
├── send_email.py                 ← sends the email
└── README.md                     ← this file
```

**How to upload:**
- On your new repo page, click **Add file** → **Upload files**
- Drag and drop all the files (create the folders manually if needed)
- Or use GitHub Desktop app for easier folder management

---

### Step 3 — Get Your Anthropic API Key

1. Go to **platform.anthropic.com**
2. Sign in and click **API Keys** in the left sidebar
3. Click **+ Create Key** → name it `market-daily-github`
4. **Copy the key immediately** — it won't be shown again
5. Store it safely in a password manager

---

### Step 4 — Create a Gmail App Password

> You need this because Gmail blocks direct password login for scripts.
> This is a separate 16-character password just for this automation.

1. Go to your **Google Account** → **myaccount.google.com**
2. Click **Security** in the left sidebar
3. Under "How you sign in to Google", click **2-Step Verification**
   - Enable it if not already on
4. Scroll to the bottom → click **App passwords**
5. Under "Select app" choose **Mail**
6. Under "Select device" choose **Other** → type `market-daily`
7. Click **Generate** → copy the 16-character password shown

---

### Step 5 — Add Secrets to GitHub

Your API keys must be stored as **encrypted secrets** in GitHub — never in code files.

1. Go to your `market-daily` repository on GitHub
2. Click **Settings** (top menu) → **Secrets and variables** → **Actions**
3. Click **New repository secret** and add these **3 secrets**:

| Secret Name | Value | Example |
|-------------|-------|---------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key | `sk-ant-api03-xxxxx` |
| `GMAIL_USER` | Your Gmail address | `yourname@gmail.com` |
| `GMAIL_APP_PASS` | Your Gmail App Password | `abcd efgh ijkl mnop` |
| `RECIPIENT_EMAIL` | Where to send the report | `yourname@gmail.com` |

> `GMAIL_USER` and `RECIPIENT_EMAIL` can be the same address if you want
> to send to yourself, or different if sending to another inbox.

---

### Step 6 — Test It Manually

Before waiting until 8am, trigger the workflow manually to make sure everything works:

1. Go to your repo → click **Actions** tab
2. Click **Daily Market Report** in the left sidebar
3. Click **Run workflow** → **Run workflow** (green button)
4. Watch the logs — green ticks = success ✅
5. Check your inbox for the report email (may take 1–2 minutes)

If you see a red ✗, click on the failed step to see the error log.

---

### Step 7 — You're Done! 🎉

The workflow runs automatically at **8:00 AM SGT every weekday (Mon–Fri)**.

- ✉️ You'll receive an email: `📊 Global Market Daily — Monday, 04 May 2026`
- 📎 The email contains the report inline + an attached `.html` file
- 📁 Reports are also saved in GitHub Actions → **Artifacts** for 30 days

---

## Schedule

```
Cron: 0 0 * * 1-5
```

| Day | Time (SGT) | Time (UTC) |
|-----|-----------|-----------|
| Monday–Friday | 8:00 AM | 12:00 AM (midnight) |
| Saturday–Sunday | ❌ No report | — |

To change the time, edit `.github/workflows/market-daily.yml` line:
```yaml
- cron: '0 0 * * 1-5'   # Format: minute hour day month weekday
```

Examples:
- `'0 1 * * 1-5'` → 9:00 AM SGT
- `'30 0 * * 1-5'` → 8:30 AM SGT
- `'0 0 * * *'` → 8:00 AM SGT every day including weekends

---

## Estimated Costs

| Item | Cost |
|------|------|
| GitHub Actions | **Free** (2,000 min/month on free plan; report takes ~2 min) |
| Claude API per report | **~$0.03–0.05** (Sonnet; ~3K input + 7K output tokens) |
| Claude API per month (22 weekdays) | **~$0.66–$1.10** |
| Gmail SMTP | **Free** |

---

## Troubleshooting

**Email not arriving?**
- Check your spam folder
- Verify `GMAIL_APP_PASS` has no spaces (remove them when pasting)
- Confirm 2-Step Verification is enabled on your Google account

**`Error: ANTHROPIC_API_KEY not set`**
- Double-check the secret name is exactly `ANTHROPIC_API_KEY` (case-sensitive)

**`Authentication failed` for Gmail**
- App Password must be generated after enabling 2-Step Verification
- Use the App Password, not your regular Gmail password

**Report looks empty or malformed**
- Run the workflow manually and check the logs for the `generate_report.py` step
- The Claude API output is printed in the logs for debugging

**Workflow not triggering at 8am**
- GitHub Actions cron can be delayed by up to 15 minutes during high load
- The `workflow_dispatch` trigger lets you run it manually anytime

---

## File Reference

| File | Purpose |
|------|---------|
| `.github/workflows/market-daily.yml` | Scheduler — runs at 8am SGT Mon–Fri |
| `generate_report.py` | Calls Claude API, saves `report.html` |
| `send_email.py` | Emails `report.html` via Gmail SMTP |

---

## Customisation

**Change what the report covers:** Edit the `SYSTEM` and `PROMPT` variables in `generate_report.py`

**Change the model:** Replace `claude-sonnet-4-20250514` with `claude-opus-4-6` for more depth (higher cost) or `claude-haiku-4-5-20251001` for faster/cheaper generation

**Send to multiple recipients:** In `send_email.py`, change:
```python
RECIPIENT_EMAIL = os.environ["RECIPIENT_EMAIL"]
```
to:
```python
RECIPIENT_EMAIL = "you@gmail.com, colleague@company.com"
```
And add a comma-separated list in the `RECIPIENT_EMAIL` secret.

**Add a Slack notification:** After the email step, add a `curl` command to a Slack webhook URL stored as another secret.
