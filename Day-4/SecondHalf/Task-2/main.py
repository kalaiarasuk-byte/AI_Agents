
import sqlite3
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).parent
DB_FILE = BASE_DIR / "research.db"
HTML_FILE = BASE_DIR / "approval.html"
SENT_FOLDER = BASE_DIR / "sent_emails"

app = FastAPI(title="CRM Email Approval System")


# ---------------- DATABASE ----------------

def get_connection():
    conn = sqlite3.connect(DB_FILE, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def setup_database():
    conn = get_connection()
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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS approval_decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER,
            reviewer TEXT,
            decision TEXT,
            reason TEXT,
            decision_time TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crm_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prospect_id TEXT NOT NULL,
            email_subject TEXT NOT NULL,
            body TEXT NOT NULL,
            sent_at TEXT NOT NULL,
            run_id TEXT NOT NULL,
            UNIQUE(prospect_id, run_id)
        )
    """)

    cursor.execute("""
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


setup_database()


# ---------------- REQUEST MODELS ----------------

class ApprovalRequest(BaseModel):
    reviewer: str = "Admin"
    reason: str = ""


class EditApprovalRequest(BaseModel):
    reviewer: str = "Admin"
    subject: str = Field(min_length=5)
    body: str = Field(min_length=20)
    reason: str = "Edited and approved"


class RejectRequest(BaseModel):
    reviewer: str = "Admin"
    reason: str = Field(min_length=3)


# ---------------- AUDIT LOG ----------------

def add_audit_log(
    cursor,
    run_id,
    company,
    step,
    status,
    details
):
    cursor.execute("""
        INSERT INTO audit_trail
        (run_id, company, step, status, details, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        run_id,
        company,
        step,
        status,
        details,
        datetime.now().isoformat()
    ))


# ---------------- HOME PAGE ----------------

@app.get("/")
def home():
    if not HTML_FILE.exists():
        raise HTTPException(404, "approval.html not found")

    return FileResponse(HTML_FILE)


# ---------------- LIST DRAFTS ----------------

@app.get("/api/drafts")
def get_drafts():
    conn = get_connection()

    rows = conn.execute("""
        SELECT
            d.*,
            r.research_notes
        FROM email_drafts d
        LEFT JOIN research r
            ON r.run_id = d.run_id
            AND r.company = d.company
            AND r.id = (
                SELECT MAX(r2.id)
                FROM research r2
                WHERE r2.run_id = d.run_id
                AND r2.company = d.company
            )
        ORDER BY d.id
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# ---------------- APPROVE ----------------

@app.post("/api/drafts/{draft_id}/approve")
def approve_draft(
    draft_id: int,
    request: ApprovalRequest
):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        draft = cursor.execute("""
            SELECT * FROM email_drafts WHERE id = ?
        """, (draft_id,)).fetchone()

        if draft is None:
            raise HTTPException(404, "Draft not found")

        if draft["status"] != "DRAFT":
            raise HTTPException(
                400,
                "Only DRAFT emails can be approved"
            )

        now = datetime.now().isoformat()

        cursor.execute("""
            UPDATE email_drafts
            SET status = 'APPROVED'
            WHERE id = ? AND status = 'DRAFT'
        """, (draft_id,))

        cursor.execute("""
            INSERT INTO approval_decisions
            (draft_id, reviewer, decision, reason, decision_time)
            VALUES (?, ?, ?, ?, ?)
        """, (
            draft_id,
            request.reviewer,
            "APPROVED",
            request.reason,
            now
        ))

        add_audit_log(
            cursor,
            draft["run_id"],
            draft["company"],
            "email_approval",
            "APPROVED",
            request.reason
        )

        conn.commit()

        return {"message": "Draft approved"}

    except HTTPException:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- EDIT AND APPROVE ----------------

@app.post("/api/drafts/{draft_id}/edit-approve")
def edit_and_approve(
    draft_id: int,
    request: EditApprovalRequest
):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        draft = cursor.execute("""
            SELECT * FROM email_drafts WHERE id = ?
        """, (draft_id,)).fetchone()

        if draft is None:
            raise HTTPException(404, "Draft not found")

        if draft["status"] != "DRAFT":
            raise HTTPException(
                400,
                "Only DRAFT emails can be edited"
            )

        now = datetime.now().isoformat()

        cursor.execute("""
            UPDATE email_drafts
            SET subject = ?,
                body = ?,
                status = 'APPROVED'
            WHERE id = ? AND status = 'DRAFT'
        """, (
            request.subject,
            request.body,
            draft_id
        ))

        cursor.execute("""
            INSERT INTO approval_decisions
            (draft_id, reviewer, decision, reason, decision_time)
            VALUES (?, ?, ?, ?, ?)
        """, (
            draft_id,
            request.reviewer,
            "EDITED_AND_APPROVED",
            request.reason,
            now
        ))

        add_audit_log(
            cursor,
            draft["run_id"],
            draft["company"],
            "email_edited_and_approved",
            "APPROVED",
            request.reason
        )

        conn.commit()

        return {"message": "Email edited and approved"}

    except HTTPException:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- REJECT ----------------

@app.post("/api/drafts/{draft_id}/reject")
def reject_draft(
    draft_id: int,
    request: RejectRequest
):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        draft = cursor.execute("""
            SELECT * FROM email_drafts WHERE id = ?
        """, (draft_id,)).fetchone()

        if draft is None:
            raise HTTPException(404, "Draft not found")

        if draft["status"] != "DRAFT":
            raise HTTPException(
                400,
                "Only DRAFT emails can be rejected"
            )

        now = datetime.now().isoformat()

        cursor.execute("""
            UPDATE email_drafts
            SET status = 'REJECTED'
            WHERE id = ? AND status = 'DRAFT'
        """, (draft_id,))

        cursor.execute("""
            INSERT INTO approval_decisions
            (draft_id, reviewer, decision, reason, decision_time)
            VALUES (?, ?, ?, ?, ?)
        """, (
            draft_id,
            request.reviewer,
            "REJECTED",
            request.reason,
            now
        ))

        add_audit_log(
            cursor,
            draft["run_id"],
            draft["company"],
            "email_rejected",
            "REJECTED",
            request.reason
        )

        conn.commit()

        return {"message": "Draft rejected"}

    except HTTPException:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- MOCK SEND + CRM LOG ----------------

@app.post("/api/drafts/{draft_id}/send")
def send_draft(draft_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Lock database for this transaction
        conn.execute("BEGIN IMMEDIATE")

        draft = cursor.execute("""
            SELECT * FROM email_drafts WHERE id = ?
        """, (draft_id,)).fetchone()

        if draft is None:
            raise HTTPException(404, "Draft not found")

        if draft["status"] == "SENT":
            existing = cursor.execute("""
                SELECT id FROM crm_activities
                WHERE prospect_id = ? AND run_id = ?
            """, (
                draft["company"],
                draft["run_id"]
            )).fetchone()

            return {
                "message": "Already sent. No duplicate created.",
                "crm_activity_id": (
                    existing["id"] if existing else None
                )
            }

        if draft["status"] != "APPROVED":
            raise HTTPException(
                400,
                "Only APPROVED emails can be sent"
            )

        prospect_id = draft["company"]
        run_id = draft["run_id"]

        existing = cursor.execute("""
            SELECT id FROM crm_activities
            WHERE prospect_id = ? AND run_id = ?
        """, (prospect_id, run_id)).fetchone()

        if existing:
            cursor.execute("""
                UPDATE email_drafts
                SET status = 'SENT'
                WHERE id = ?
            """, (draft_id,))

            conn.commit()

            return {
                "message": "CRM activity already exists",
                "crm_activity_id": existing["id"]
            }

        sent_at = datetime.now().isoformat()

        # Save mock email to a text file
        SENT_FOLDER.mkdir(exist_ok=True)

        safe_name = "".join(
            char if char.isalnum() else "_"
            for char in prospect_id
        )

        file_path = SENT_FOLDER / f"{safe_name}_{draft_id}.txt"

        with open(file_path, "w", encoding="utf-8") as file:
            file.write(f"To: {draft['contact_name']}\n")
            file.write(f"Company: {prospect_id}\n")
            file.write(f"Subject: {draft['subject']}\n\n")
            file.write(draft["body"])

        print(f"MOCK EMAIL SENT: {prospect_id}")

        # CRM activity insert
        cursor.execute("""
            INSERT INTO crm_activities
            (prospect_id, email_subject, body, sent_at, run_id)
            VALUES (?, ?, ?, ?, ?)
        """, (
            prospect_id,
            draft["subject"],
            draft["body"],
            sent_at,
            run_id
        ))

        crm_activity_id = cursor.lastrowid

        # Change state to SENT
        cursor.execute("""
            UPDATE email_drafts
            SET status = 'SENT'
            WHERE id = ?
        """, (draft_id,))

        # Audit trail linked with run_id
        add_audit_log(
            cursor,
            run_id,
            prospect_id,
            "email_sent",
            "SUCCESS",
            f"CRM activity ID: {crm_activity_id}"
        )

        conn.commit()

        return {
            "message": "Email sent and CRM activity logged",
            "crm_activity_id": crm_activity_id,
            "file": str(file_path)
        }

    except HTTPException:
        conn.rollback()
        raise

    except sqlite3.IntegrityError:
        conn.rollback()
        raise HTTPException(
            409,
            "Duplicate CRM activity prevented"
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ---------------- CRM ACTIVITIES ----------------

@app.get("/api/crm-activities")
def get_crm_activities():
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM crm_activities
        ORDER BY id
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# ---------------- APPROVAL DECISIONS ----------------

@app.get("/api/decisions")
def get_decisions():
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM approval_decisions
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# ---------------- AUDIT TRAIL ----------------

@app.get("/api/audit-trail")
def get_audit_trail():
    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM audit_trail
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]
