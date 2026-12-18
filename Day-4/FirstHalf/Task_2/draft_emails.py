
import sqlite3
import json

from email_drafter import create_email_draft


DB_FILE = "research.db"
RUN_ID = "run_2026_001"


def setup_draft_table():

    conn = sqlite3.connect(DB_FILE)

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

    conn.commit()
    conn.close()


def generate_all_drafts():

    setup_draft_table()

    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row

    # Get latest research record for each company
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
    """, (RUN_ID,)).fetchall()

    drafts_created = 0

    for row in rows:

        prospect = {
            "company": row["company"],
            "contact_name": row["contact_name"],
            "email": row["email"],
            "industry": "",
            "size": ""
        }

        # Read industry from prospects CSV
        import csv

        with open(
            "data/prospects.csv",
            "r",
            encoding="utf-8"
        ) as file:

            prospects = list(csv.DictReader(file))

        for item in prospects:
            if item["company"] == row["company"]:
                prospect["industry"] = item["industry"]
                prospect["size"] = item["size"]
                break

        research_notes = json.loads(row["research_notes"])

        # Generate and validate email
        draft = create_email_draft(
            prospect,
            research_notes
        )

        conn.execute("""
            INSERT INTO email_drafts
            (run_id, company, contact_name, subject,
             body, personalisation_points, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (
            RUN_ID,
            row["company"],
            row["contact_name"],
            draft.subject,
            draft.body,
            json.dumps(draft.personalisation_points),
            "DRAFT"
        ))

        drafts_created += 1

        print(f"Draft created: {row['company']}")

    conn.commit()
    conn.close()

    print("\nTotal drafts created:", drafts_created)


if __name__ == "__main__":
    generate_all_drafts()
