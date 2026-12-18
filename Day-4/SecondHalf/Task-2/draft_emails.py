
import sqlite3
import json
from datetime import datetime

from prospect_reader import read_prospects
from email_drafter import create_email_draft

DB_FILE = "research.db"
RUN_ID = "run_2026_001"


def generate_drafts():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS email_drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            company TEXT,
            contact_name TEXT,
            subject TEXT,
            body TEXT,
            personalisation_points TEXT,
            status TEXT DEFAULT 'DRAFT',
            created_at TEXT
        )
    """)

    prospects = read_prospects()

    research_rows = cursor.execute("""
        SELECT company, research_notes
        FROM research
        WHERE run_id = ? AND status = 'SUCCESS'
    """, (RUN_ID,)).fetchall()

    research_map = {
        company: notes
        for company, notes in research_rows
    }

    count = 0

    for prospect in prospects:
        company = prospect["company"]

        if company not in research_map:
            continue

        draft = create_email_draft(
            prospect,
            research_map[company]
        )

        cursor.execute("""
            INSERT INTO email_drafts
            (run_id, company, contact_name, subject, body,
             personalisation_points, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            RUN_ID,
            company,
            prospect["contact_name"],
            draft.subject,
            draft.body,
            json.dumps(draft.personalisation_points),
            "DRAFT",
            datetime.now().isoformat()
        ))

        count += 1

    conn.commit()
    conn.close()

    print(f"Generated {count} email drafts")


if __name__ == "__main__":
    generate_drafts()
