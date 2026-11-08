
---

# Scroll Forge Studio — Budget Tools Directory

Small studio. Tested templates. Instant download, no subscription.
Store: https://scrollforge-store.vercel.app

## Free
- Free Budget Spreadsheet (starter): https://scrollforge.gumroad.com/l/free-budget-spreadsheet

## Budget & money
- Paycheck Peace — monthly budget spreadsheet: https://scrollforge.gumroad.com/l/paycheck-peace-budget
- Payday Budget Tracker Pro: https://scrollforge.gumroad.com/l/budget-spreadsheet-pro
- Annual Budget Command Center: https://scrollforge.gumroad.com/l/annual-budget-spreadsheet
- Debt Snowball Destroyer: https://scrollforge.gumroad.com/l/debt-snowball-destroyer
- 52-Week Savings Challenge: https://scrollforge.gumroad.com/l/52-week-savings-challenge
- First-Home Affordability HQ: https://scrollforge.gumroad.com/l/home-buying-calculator
- Freelancer Rate Calculator: https://scrollforge.gumroad.com/l/freelancer-rate-calculator
- Wedding Budget Command Center: https://scrollforge.gumroad.com/l/wedding-budget-command-center

## Focus & career
- ADHD Daily Reset: https://scrollforge.gumroad.com/l/adhd-daily-reset
- Job-Winner Resume Kit: https://scrollforge.gumroad.com/l/job-winner-resume-kit
- Interview Winner Kit: https://scrollforge.gumroad.com/l/interview-questions-guide
- Teacher Sub Plan Kit: https://scrollforge.gumroad.com/l/teacher-sub-plan-kit

## AI & creator prompts
- AI Side-Hustle Prompt Vault: https://scrollforge.gumroad.com/l/ai-side-hustle-prompt-vault
- ChatGPT Content Engine: https://scrollforge.gumroad.com/l/chatgpt-content-engine
- Faceless Content Prompt Vault: https://scrollforge.gumroad.com/l/faceless-content-prompts

Launch week code: WAROCT (up to 40% off, first 25 redemptions per tool).

## Gumroad-ready covers

`gumroad-ready/` contains every cover standardized to Gumroad's recommended
cover spec: **1280 x 720 px, 16:9, 72 DPI, PNG** (originals kept untouched).
Square covers were fit by height onto a 16:9 canvas with a blurred background
fill, so no titles, price badges, or artwork are cropped.

To fix covers that show as missing/broken on Gumroad:
1. Re-upload each product's cover from `gumroad-ready/store/` (Edit product → Cover).
2. Keep filenames simple — avoid `# $ _ + & ; : %` in cover filenames (Gumroad rejects those).
3. Covers must be at least 1280x720; thumbnails (optional, square ≥600x600) are separate uploads.
4. Regenerate anytime with: `python3 tools/fix_covers.py`

## Cover watchdog (cron job)

So a product can never be posted without a cover image, `tools/ensure_covers.py`
runs on a cron job (hourly). It:

1. Reads `tools/products.json` **and** every `gumroad.com/l/<slug>` link in this README
2. If a product has no source cover in `store/`, it **generates a branded cover
   automatically** from the product's title/price metadata
3. Rebuilds the `gumroad-ready/` 1280x720 version for anything new or changed
4. Logs to `logs/ensure_covers.log` (exit code 1 if anything fails)

Install the cron job once on the host machine:

```sh
sh tools/install_cron.sh        # or add tools/crontab.txt via `crontab -e`
```

Test it anytime with: `python3 tools/ensure_covers.py`

When you post a new product on Gumroad, just add its link line to this README
(or an entry in `tools/products.json`) — the next cron run creates and
formats its cover automatically.
