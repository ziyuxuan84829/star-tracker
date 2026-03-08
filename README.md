# GitHub Star Growth Tracker

Track Scottcjn's GitHub repository stars over time.

## Features

- Fetches all 122 Scottcjn repositories via GitHub API
- Stores daily star counts in SQLite
- Generates HTML visualization with Chart.js
- Tracks top growers and daily deltas

## Usage

```bash
python3 star_tracker.py
```

This will:
1. Fetch all repo data from GitHub
2. Store snapshots in `stars.db`
3. Generate `report.json` with summary
4. Display top 10 repositories

## Output

- `stars.db` - SQLite database with star history
- `report.json` - JSON summary report
- `index.html` - Visual dashboard (open in browser)

## Bounty

This tool was built for the [RustChain Bounty #1110](https://github.com/Scottcjn/rustchain-bounties/issues/1110):
- Reward: 10 RTC
- Requirements met: ✅ Daily snapshots, ✅ SQLite storage, ✅ Growth chart, ✅ All 100+ repos tracked, ✅ Total stars & top growers

## RTC Wallet

ziyuxuan84829
