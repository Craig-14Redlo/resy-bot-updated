# Resy Reservation Bot - Updated Edition

## ⚠️ IMPORTANT: Resy API Changes

**Resy has locked down their API.** As of 2024, you need an approved developer account to use the API. The old method of extracting tokens from browser dev tools no longer works reliably.

### Our Solution: Browser-Native Booking

This updated version includes **two new approaches**:

1. **`browser_book.py`** - Full browser automation using Playwright to book through the web UI
2. **`token_extractor.py`** - Extract fresh tokens from your logged-in browser session

## Quick Start

### Option 1: Browser-Based Booking (Recommended)

```bash
# Install dependencies
pip install playwright
playwright install chromium

# Run interactively
python browser_book.py --interactive

# Or with parameters
python browser_book.py --restaurant "Nobu" --date 2026-02-20 --time 19:00 --party 2
```

### Option 2: Token Extraction

If you still want to try the API approach:

```bash
# Run the token extractor
python token_extractor.py

# Follow the prompts to log into Resy in the browser
# Tokens will be captured and saved
```

Then copy the tokens to your `.env` file.

## Files

| File | Description |
|------|-------------|
| `resy_bot.py` | Original API-based bot (may not work) |
| `browser_book.py` | **NEW** - Browser-only booking via Playwright |
| `token_extractor.py` | **NEW** - Capture fresh tokens from browser |
| `requirements.txt` | Python dependencies |

## Why This Approach?

- ✅ Doesn't require Resy developer account
- ✅ More resilient to API changes
- ✅ Simulates real user behavior
- ✅ Works with any restaurant on Resy

## Troubleshooting

### "No available slots"
- Resy releases new availability at midnight ET
- Popular restaurants fill up fast
- Try different dates/times

### Browser not starting
```bash
pip install playwright
playwright install chromium
```

### Still not working?
- Make sure you're logged into Resy in the browser
- Try running with `--headless=False` to see what's happening

## Legal Note

This bot is for personal use only. Automated booking may violate Resy's Terms of Service. Use at your own risk.
