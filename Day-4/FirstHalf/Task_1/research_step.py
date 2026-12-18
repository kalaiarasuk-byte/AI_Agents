
import asyncio
import sqlite3
import json
from datetime import datetime

from prospect_reader import read_prospects
from tools.search_tool import search_company


DB_FILE = "research.db"
RUN_ID = "run_2026_001"
MAX_CONCURRENCY = 3


# Create database tables
def setup_database():
    conn = sqlite3.connect(DB_FILE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS research (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            company TEXT,
            contact_name TEXT,
            email TEXT,
            research_notes TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_trail (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT,
            company TEXT,
            step TEXT,
            status TEXT,
            details TEXT,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()


# Save every step in audit trail
def audit_log(company, step, status, details):
    conn = sqlite3.connect(DB_FILE)

    conn.execute("""
        INSERT INTO audit_trail
        (run_id, company, step, status, details, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        RUN_ID,
        company,
        step,
        status,
        details,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


# Save research notes in database
def save_research(prospect, notes, status):
    conn = sqlite3.connect(DB_FILE)

    conn.execute("""
        INSERT INTO research
        (run_id, company, contact_name, email,
         research_notes, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        RUN_ID,
        prospect["company"],
        prospect["contact_name"],
        prospect["email"],
        json.dumps(notes),
        status,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


# Research one prospect
async def research_prospect(prospect, semaphore):

    company = prospect["company"]

    async with semaphore:

        audit_log(
            company,
            "research_started",
            "STARTED",
            "Company research started"
        )

        try:
            # Mock search runs asynchronously
            await asyncio.sleep(0.5)

            result = await asyncio.to_thread(
                search_company,
                company
            )

            if result is None:
                save_research(
                    prospect,
                    {"message": "No research found"},
                    "NO_RESEARCH"
                )

                audit_log(
                    company,
                    "research_completed",
                    "NO_RESEARCH",
                    "No search result found"
                )

                return {
                    "company": company,
                    "status": "NO_RESEARCH"
                }

            save_research(
                prospect,
                result,
                "SUCCESS"
            )

            audit_log(
                company,
                "research_completed",
                "SUCCESS",
                "Research notes saved successfully"
            )

            print(f"Research completed: {company}")

            return {
                "company": company,
                "status": "SUCCESS"
            }

        except Exception as error:

            audit_log(
                company,
                "research_failed",
                "FAILED",
                str(error)
            )

            save_research(
                prospect,
                {"error": str(error)},
                "FAILED"
            )

            return {
                "company": company,
                "status": "FAILED"
            }


# Main research process
async def run_research():

    setup_database()

    print("Starting Sales Outreach Research...")
    print("Run ID:", RUN_ID)

    prospects = read_prospects()

    semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

    tasks = [
        research_prospect(prospect, semaphore)
        for prospect in prospects
    ]

    results = await asyncio.gather(*tasks)

    successful = sum(
        1 for result in results
        if result["status"] == "SUCCESS"
    )

    no_research = sum(
        1 for result in results
        if result["status"] == "NO_RESEARCH"
    )

    failed = sum(
        1 for result in results
        if result["status"] == "FAILED"
    )

    audit_log(
        "ALL",
        "run_completed",
        "COMPLETED",
        f"Success: {successful}, No research: {no_research}, Failed: {failed}"
    )

    print("\n===== RESEARCH SUMMARY =====")
    print(
        f"Researched {successful}/{len(prospects)} prospects "
        f"({no_research} no result)"
    )
    print("Failed:", failed)
    print("Run id:", RUN_ID)
    print("Concurrency limit:", MAX_CONCURRENCY)
    print("Database:", DB_FILE)


if __name__ == "__main__":
    asyncio.run(run_research())
