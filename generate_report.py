"""
generate_report.py
Calls the Claude API to generate a daily global market report and saves it as report.html
"""

import anthropic
import os
from datetime import date, datetime

# ── Date & context ──────────────────────────────────────────────────────────
today        = date.today()
today_str    = today.strftime("%A, %d %B %Y")
today_iso    = today.isoformat()                     # e.g. 2026-05-04
day_of_week  = today.strftime("%A")

# Write date to env file so the upload-artifact step can use it
with open(os.environ.get("GITHUB_ENV", "/dev/null"), "a") as f:
    f.write(f"REPORT_DATE={today_iso}\n")

print(f"Generating market report for {today_str}…")

# ── Claude client ────────────────────────────────────────────────────────────
client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from environment

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM = f"""You are a senior markets analyst writing a professional daily market brief.
Today is {today_str}. Be concise, data-driven, and structured.

Your report covers:
- Global macro backdrop (geopolitical, central bank policy)
- US rates: Fed funds, SOFR, US 2Y and 10Y Treasury yields
- G10 interbank rates: SONIA (GBP), EURIBOR 3M (EUR), TONAR/TIBOR (JPY), SARON (CHF), CORRA (CAD)
- Asia interbank benchmarks: SORA (SGD), HIBOR (HKD), SHIBOR/LPR (CNY), KORIBOR (KRW), TAIBOR (TWD), MIBOR (INR), JIBOR (IDR), KLIBOR (MYR)
- Central bank policy rates with direction/trend for: Fed, BOJ, MAS, PBOC, BOK, RBI, Bank Indonesia, ECB, BOE
- Government bond yields (10Y): US, Germany, UK, Japan, Singapore, China, India, Indonesia, Korea
- FX vs USD: EUR, GBP, JPY, AUD and Asia pairs: SGD, CNY, HKD, JPY, KRW, TWD, INR, IDR
- Equity indices: S&P 500, NASDAQ, Dow, Nikkei, Hang Seng, CSI 300, STI, KOSPI, TAIEX, Sensex, JCI, ASX 200
- Commodities: WTI crude, Brent crude, Gold, Silver
- Trend analysis: direction arrows (↑↓→) for each rate vs 1 week ago
- Country commentaries: Singapore, China, Hong Kong, Japan, Korea, Taiwan, India, Indonesia

Use this HTML template structure exactly. Fill in all [PLACEHOLDER] values with your best
current estimates based on your knowledge and any recent developments you are aware of.
Be explicit when a value is estimated vs confirmed. Use ↑ ↓ → for trend arrows.
"""

# ── User prompt ───────────────────────────────────────────────────────────────
PROMPT = f"""Generate today's full market daily report for {today_str}.

Return ONLY a complete, self-contained HTML document. No markdown, no explanation outside the HTML.

The HTML should:
1. Have a dark terminal-style theme (background #080b0f, accent gold #f0a500)
2. Include a header with today's date
3. Have sections for: Executive Summary, Central Bank Rates, Key Interbank Rates, Bond Yields, FX Rates, Equity Indices, Commodities, Asia Country Commentary
4. Use color coding: green (#00d68f) for positive/rising, red (#ff4d4d) for negative/falling, grey for flat
5. Include trend arrows (↑ ↓ →) next to each rate vs prior week
6. Have a data table for each section with clean formatting
7. End with a disclaimer: "For informational purposes only. Not investment advice."
8. Be fully standalone — all CSS embedded in <style> tags, no external dependencies

Make it professional, comprehensive, and ready to read in an email client.
Keep total HTML under 150KB.
"""

# ── API call ──────────────────────────────────────────────────────────────────
print("Calling Claude API…")
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=8000,
    system=SYSTEM,
    messages=[{"role": "user", "content": PROMPT}]
)

raw_html = response.content[0].text
print(f"Received {len(raw_html):,} characters from Claude API.")

# ── Strip markdown fences if present ─────────────────────────────────────────
if raw_html.strip().startswith("```"):
    lines = raw_html.strip().splitlines()
    # Remove first and last fence lines
    raw_html = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

# ── Save report ───────────────────────────────────────────────────────────────
output_file = "report.html"
with open(output_file, "w", encoding="utf-8") as f:
    f.write(raw_html)

print(f"✓ Report saved to {output_file}")

# ── Usage stats ───────────────────────────────────────────────────────────────
usage = response.usage
print(f"  Input tokens:  {usage.input_tokens:,}")
print(f"  Output tokens: {usage.output_tokens:,}")
est_cost = (usage.input_tokens * 3 + usage.output_tokens * 15) / 1_000_000
print(f"  Est. cost:     ${est_cost:.4f} USD")
