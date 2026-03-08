#!/usr/bin/env python3
"""
GitHub Star Growth Tracker
Tracks Scottcjn repo stars over time and generates visualizations.
"""

import sqlite3
import requests
import os
from datetime import datetime, date
import json

DB_PATH = "stars.db"
GITHUB_API = "https://api.github.com"
OWNER = "Scottcjn"

def init_db():
    """Initialize SQLite database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS snapshots
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  snapshot_date TEXT NOT NULL,
                  repo_name TEXT NOT NULL,
                  stars INTEGER NOT NULL,
                  UNIQUE(snapshot_date, repo_name))''')
    c.execute('''CREATE TABLE IF NOT EXISTS repo_stats
                 (repo_name TEXT PRIMARY KEY,
                  created_date TEXT,
                  total_stars INTEGER DEFAULT 0)''')
    conn.commit()
    return conn

def get_all_repos():
    """Fetch all repos for the owner."""
    repos = []
    page = 1
    while True:
        resp = requests.get(
            f"{GITHUB_API}/users/{OWNER}/repos",
            params={"per_page": 100, "page": page, "type": "all"}
        )
        if resp.status_code != 200:
            print(f"Error fetching repos: {resp.status_code}")
            break
        data = resp.json()
        if not data:
            break
        repos.extend(data)
        page += 1
    return repos

def take_snapshot(conn):
    """Take a snapshot of all repo stars."""
    repos = get_all_repos()
    today = date.today().isoformat()
    cursor = conn.cursor()
    
    total_stars = 0
    for repo in repos:
        name = repo['name']
        stars = repo['stargazers_count']
        total_stars += stars
        
        try:
            cursor.execute(
                "INSERT INTO snapshots (snapshot_date, repo_name, stars) VALUES (?, ?, ?)",
                (today, name, stars)
            )
        except sqlite3.IntegrityError:
            cursor.execute(
                "UPDATE snapshots SET stars = ? WHERE snapshot_date = ? AND repo_name = ?",
                (stars, today, name)
            )
        
        # Update repo stats
        cursor.execute(
            "INSERT OR REPLACE INTO repo_stats (repo_name, total_stars) VALUES (?, ?)",
            (name, stars)
        )
    
    conn.commit()
    print(f"Snapshot taken: {len(repos)} repos, {total_stars} total stars")
    return repos, total_stars

def get_history(conn, repo_name=None):
    """Get star history for a repo or all repos."""
    cursor = conn.cursor()
    if repo_name:
        cursor.execute(
            "SELECT snapshot_date, repo_name, stars FROM snapshots WHERE repo_name = ? ORDER BY snapshot_date",
            (repo_name,)
        )
    else:
        cursor.execute(
            "SELECT snapshot_date, repo_name, stars FROM snapshots ORDER BY snapshot_date, repo_name"
        )
    return cursor.fetchall()

def generate_report(conn):
    """Generate a summary report."""
    cursor = conn.cursor()
    
    # Total stars today
    cursor.execute("""
        SELECT snapshot_date, SUM(stars) as total 
        FROM snapshots 
        GROUP BY snapshot_date 
        ORDER BY snapshot_date DESC 
        LIMIT 1
    """)
    row = cursor.fetchone()
    total_stars = row[1] if row else 0
    
    # Top repos
    cursor.execute("SELECT repo_name, total_stars FROM repo_stats ORDER BY total_stars DESC LIMIT 10")
    top_repos = cursor.fetchall()
    
    return {
        "total_stars": total_stars,
        "top_repos": top_repos,
        "snapshot_date": date.today().isoformat()
    }

def main():
    conn = init_db()
    
    # Take snapshot
    repos, total = take_snapshot(conn)
    
    # Generate report
    report = generate_report(conn)
    
    print("\n=== Star Growth Report ===")
    print(f"Date: {report['snapshot_date']}")
    print(f"Total Stars: {report['total_stars']}")
    print(f"Total Repos: {len(repos)}")
    print("\nTop 10 Repos:")
    for name, stars in report['top_repos']:
        print(f"  {name}: {stars} stars")
    
    # Save report
    with open("report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    conn.close()
    print("\nDone! Report saved to report.json")

if __name__ == "__main__":
    main()
