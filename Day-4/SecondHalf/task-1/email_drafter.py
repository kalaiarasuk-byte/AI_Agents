
import sqlite3
import json
import csv
from email_drafter import create_email_draft

DB_FILE = "research.db"
RUN_ID = "run_2026_001"


def generate_all_drafts():

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row

    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            company TEXT,
            contact_name TEXT,
            subject TEXT,
            body TEXT,
            personalisation_points TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    with open("data/prospects.csv", encoding="utf-8") as file:
        prospects = {
            row["company"]: row
            for row in csv.DictReader(file)
        }

    rows = conn.execute("""
        SELECT r.*
        FROM research r
        WHERE r.run_id = ?
        AND r.id = (
            SELECT MAX(r2.id)
            FROM research r2
            WHERE r2.run_id = r.run_id
              AND r2.company = r.company
        )
        AND r.status = 'SUCCESS'
    """, (RUN_ID,)).fetchall()

    for row in rows:

        prospect = prospects.get(row["company"])

        if not prospect:
            continue

        research_notes = json.loads(row["research_notes"])

        draft = create_email_draft(
            prospect,
            research_notes
        )

        conn.execute("""
            INSERT INTO email_drafts
            (run_id, company, contact_name, subject, body,
             personalisation_points, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'DRAFT', datetime('now'))
        """, (
            RUN_ID,
            row["company"],
            row["contact_name"],
            draft.subject,
            draft.body,
            json.dumps(draft.personalisation_points)
        ))

        print("Draft created:", row["company"])

    conn.commit()
    conn.close()


if __name__ == "__main__":
    generate_all_drafts()
