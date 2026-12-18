
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field


app = FastAPI(title="Sales Outreach Approval UI")

DB_FILE = Path(__file__).parent / "research.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


# Request models
class ApprovalRequest(BaseModel):
    reviewer: str = Field(min_length=2)
    reason: str = ""


class EditApprovalRequest(BaseModel):
    reviewer: str = Field(min_length=2)
    subject: str = Field(min_length=5)
    body: str = Field(min_length=20)
    reason: str = ""


class RejectRequest(BaseModel):
    reviewer: str = Field(min_length=2)
    reason: str = Field(min_length=3)


# Create decision history table
def setup_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS approval_decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER NOT NULL,
            reviewer TEXT NOT NULL,
            decision TEXT NOT NULL,
            reason TEXT,
            decision_time TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


setup_database()


def record_decision(conn, draft_id, reviewer, decision, reason):
    conn.execute("""
        INSERT INTO approval_decisions
        (draft_id, reviewer, decision, reason, decision_time)
        VALUES (?, ?, ?, ?, ?)
    """, (
        draft_id,
        reviewer,
        decision,
        reason,
        datetime.now(timezone.utc).isoformat()
    ))


# Approval UI
@app.get("/")
def home():
    return FileResponse(
        Path(__file__).parent / "approval.html"
    )


# Get drafts and their research summary
@app.get("/api/drafts")
def get_drafts():

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            d.id,
            d.run_id,
            d.company,
            d.contact_name,
            d.subject,
            d.body,
            d.personalisation_points,
            d.status,
            r.research_notes
        FROM email_drafts d
        LEFT JOIN research r
          ON r.company = d.company
         AND r.run_id = d.run_id
         AND r.id = (
             SELECT MAX(r2.id)
             FROM research r2
             WHERE r2.company = d.company
               AND r2.run_id = d.run_id
         )
        ORDER BY d.id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# Approve draft
@app.post("/api/drafts/{draft_id}/approve")
def approve_draft(draft_id: int, request: ApprovalRequest):

    conn = get_connection()

    draft = conn.execute(
        "SELECT * FROM email_drafts WHERE id = ?",
        (draft_id,)
    ).fetchone()

    if not draft:
        conn.close()
        raise HTTPException(404, "Draft not found")

    if draft["status"] != "DRAFT":
        conn.close()
        raise HTTPException(
            400,
            f"Cannot approve draft with status {draft['status']}"
        )

    conn.execute("""
        UPDATE email_drafts
        SET status = 'APPROVED'
        WHERE id = ?
    """, (draft_id,))

    record_decision(
        conn, draft_id, request.reviewer,
        "APPROVED", request.reason
    )

    conn.commit()
    conn.close()

    return {"message": "Draft approved", "status": "APPROVED"}


# Edit and approve draft
@app.post("/api/drafts/{draft_id}/edit-approve")
def edit_and_approve(
    draft_id: int,
    request: EditApprovalRequest
):

    conn = get_connection()

    draft = conn.execute(
        "SELECT * FROM email_drafts WHERE id = ?",
        (draft_id,)
    ).fetchone()

    if not draft:
        conn.close()
        raise HTTPException(404, "Draft not found")

    if draft["status"] != "DRAFT":
        conn.close()
        raise HTTPException(400, "Only DRAFT can be edited")

    conn.execute("""
        UPDATE email_drafts
        SET subject = ?, body = ?, status = 'APPROVED'
        WHERE id = ?
    """, (request.subject, request.body, draft_id))

    record_decision(
        conn, draft_id, request.reviewer,
        "EDITED_AND_APPROVED", request.reason
    )

    conn.commit()
    conn.close()

    return {
        "message": "Draft edited and approved",
        "status": "APPROVED"
    }


# Reject draft
@app.post("/api/drafts/{draft_id}/reject")
def reject_draft(draft_id: int, request: RejectRequest):

    conn = get_connection()

    draft = conn.execute(
        "SELECT * FROM email_drafts WHERE id = ?",
        (draft_id,)
    ).fetchone()

    if not draft:
        conn.close()
        raise HTTPException(404, "Draft not found")

    if draft["status"] != "DRAFT":
        conn.close()
        raise HTTPException(400, "Only DRAFT can be rejected")

    conn.execute("""
        UPDATE email_drafts
        SET status = 'REJECTED'
        WHERE id = ?
    """, (draft_id,))

    record_decision(
        conn, draft_id, request.reviewer,
        "REJECTED", request.reason
    )

    conn.commit()
    conn.close()

    return {"message": "Draft rejected", "status": "REJECTED"}


# Send only approved emails
@app.post("/api/drafts/{draft_id}/send")
def send_email(draft_id: int):

    conn = get_connection()

    draft = conn.execute(
        "SELECT * FROM email_drafts WHERE id = ?",
        (draft_id,)
    ).fetchone()

    if not draft:
        conn.close()
        raise HTTPException(404, "Draft not found")

    if draft["status"] != "APPROVED":
        conn.close()
        raise HTTPException(
            403,
            "Email cannot be sent without APPROVED status"
        )

    # Mock sending - no real email is sent
    conn.execute("""
        UPDATE email_drafts
        SET status = 'SENT'
        WHERE id = ?
    """, (draft_id,))

    record_decision(
        conn, draft_id, "SYSTEM",
        "SENT", "Mock email send completed"
    )

    conn.commit()
    conn.close()

    return {"message": "Mock email sent", "status": "SENT"}


# View decision history
@app.get("/api/decisions")
def get_decisions():

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM approval_decisions
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]
