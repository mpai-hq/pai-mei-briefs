#!/usr/bin/env python3
"""
publish.py — Pai Mei briefs publisher
Adds a new brief entry to briefs.json and pushes to GitHub Pages.

Usage:
  python3 publish.py  (interactive)
  
Or call add_brief() directly from other scripts.
"""

import json
import subprocess
import pathlib
from datetime import datetime

SITE_DIR = pathlib.Path(__file__).parent
BRIEFS_FILE = SITE_DIR / 'briefs.json'
MAX_BRIEFS = 20  # keep last N briefs on the page


def add_brief(brief: dict, push: bool = True):
    """
    Add a brief and optionally push to GitHub.
    
    brief = {
        "type": "morning" | "intraday" | "eod",
        "time": "Fri Mar 6, 2026 — 9:30 AM ET",  # auto-filled if omitted
        "tickers": [{"symbol": "QQQ", "value": "610.50", "change": "+0.3%"}, ...],
        "sections": [{"title": "🌍 World", "content": ["item1", "item2"]}, ...],
        "thesis": "One-line market read."
    }
    """
    # Load existing
    if BRIEFS_FILE.exists():
        data = json.loads(BRIEFS_FILE.read_text())
    else:
        data = {"briefs": []}

    # Auto-fill time
    if 'time' not in brief:
        brief['time'] = datetime.now().strftime('%a %b %-d, %Y — %-I:%M %p ET')

    # Prepend (newest first)
    data['briefs'].insert(0, brief)
    data['briefs'] = data['briefs'][:MAX_BRIEFS]
    data['updated'] = datetime.now().strftime('%Y-%m-%d %H:%M ET')

    BRIEFS_FILE.write_text(json.dumps(data, indent=2))
    print(f"✅ Brief added: {brief['type']} — {brief['time']}")

    if push:
        _push_to_github()


def _push_to_github():
    """Commit and push to GitHub Pages."""
    try:
        subprocess.run(['git', 'add', '-A'], cwd=SITE_DIR, check=True)
        msg = f"brief: {datetime.now().strftime('%Y-%m-%d %H:%M ET')}"
        subprocess.run(['git', 'commit', '-m', msg], cwd=SITE_DIR, check=True)
        subprocess.run(['git', 'push', 'origin', 'main'], cwd=SITE_DIR, check=True)
        print("🚀 Pushed to GitHub Pages")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Git push failed: {e}")


if __name__ == '__main__':
    # Quick test brief
    add_brief({
        "type": "morning",
        "tickers": [
            {"symbol": "QQQ", "value": "608.91", "change": "+0.2%"},
            {"symbol": "VIX", "value": "24.67", "change": "+3.1%"}
        ],
        "sections": [
            {"title": "🌍 World", "content": ["Test brief — site is live"]},
        ],
        "thesis": "Site is live. Ready for real briefs."
    })
