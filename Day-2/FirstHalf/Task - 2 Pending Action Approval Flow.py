
import sqlite3
import json
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from risk_registry import execute_tool

app = FastAPI(title="Pending Action Approval Flow")

DB_NAME = "pending_actions.db"

# Demo agent state
agent_runs = {}



def init_db():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS pending_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            tool TEXT NOT NULL,
            args TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_at TEXT NOT NULL,
            result TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()



def create_pending_action(run_id, tool, args):
    conn = sqlite3.connect(DB_NAME)

    cursor = conn.execute("""
        INSERT INTO pending_actions
        (run_id, tool, args, status, created_at)
        VALUES (?, ?, ?, 'PENDING', ?)
    """, (
        run_id,
        tool,
        json.dumps(args),
        datetime.now(timezone.utc).isoformat()
    ))

    action_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return action_id


def get_action(action_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    row = conn.execute(
        "SELECT * FROM pending_actions WHERE id = ?",
        (action_id,)
    ).fetchone()

    conn.close()

    return dict(row) if row else None


def update_action(action_id, status, result):
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        UPDATE pending_actions
        SET status = ?, result = ?
        WHERE id = ?
    """, (status, json.dumps(result), action_id))

    conn.commit()
    conn.close()


def agent_loop(run_id, task):
    """
    Demo agent decision:
    It chooses send_email for the given task.
    """

    args = {
        "to": "a@x.com",
        "subject": "Customer Follow-up",
        "body": "Hello, this is a follow-up email."
    }

    tool = "send_email"

    # Pause agent and create pending action
    action_id = create_pending_action(
        run_id,
        tool,
        args
    )

    agent_runs[run_id] = {
        "task": task,
        "status": "PAUSED",
        "pending_action_id": action_id
    }

    return {
        "run_id": run_id,
        "tool": tool,
        "args": args,
        "status": "PENDING",
        "pending_action_id": action_id
    }


def resume_agent(run_id, decision, result):
    if run_id not in agent_runs:
        return {"error": "Agent run not found"}

    if decision == "APPROVED":
        answer = "Email sent successfully. Agent run continues."
    else:
        answer = "Email not sent (rejected by reviewer)"

    agent_runs[run_id]["status"] = "COMPLETED"
    agent_runs[run_id]["answer"] = answer

    return {
        "run_id": run_id,
        "status": "COMPLETED",
        "tool_result": result,
        "agent_answer": answer
    }



@app.post("/run-agent")
def start_agent():
    run_id = datetime.now(timezone.utc).strftime(
        "run_%Y%m%d%H%M%S%f"
    )

    task = "Send email to customer"

    result = agent_loop(run_id, task)

    print("Agent wants:", result)

    return result


@app.get("/pending-actions")
def list_pending_actions():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT * FROM pending_actions
        WHERE status = 'PENDING'
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


@app.post("/pending-actions/{action_id}/approve")
def approve_action(action_id: int):

    action = get_action(action_id)

    if not action:
        raise HTTPException(
            status_code=404,
            detail="Pending action not found"
        )

    if action["status"] != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="Action is already processed"
        )

    args = json.loads(action["args"])

    # Execute only after approval
    result = execute_tool(
        action["tool"],
        args,
        approved=True
    )

    update_action(
        action_id,
        "APPROVED",
        result
    )

    # Resume agent
    response = resume_agent(
        action["run_id"],
        "APPROVED",
        result
    )

    return {
        "message": "Action approved and executed",
        "result": response
    }



@app.post("/pending-actions/{action_id}/reject")
def reject_action(action_id: int):

    action = get_action(action_id)

    if not action:
        raise HTTPException(
            status_code=404,
            detail="Pending action not found"
        )

    if action["status"] != "PENDING":
        raise HTTPException(
            status_code=400,
            detail="Action is already processed"
        )

    rejection = "Email not sent (rejected by reviewer)"

    update_action(
        action_id,
        "REJECTED",
        rejection
    )

    # Resume agent with rejection
    response = resume_agent(
        action["run_id"],
        "REJECTED",
        rejection
    )

    return {
        "message": "Action rejected",
        "result": response
    }
