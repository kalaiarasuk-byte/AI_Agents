
import json
import re
from datetime import datetime, timezone
from pathlib import Path

# Audit log file
LOG_FILE = Path(__file__).parent / "data" / "audit_log.jsonl"


def mask_sensitive(data):

    if isinstance(data, dict):
        return {
            key: mask_sensitive(value)
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [mask_sensitive(item) for item in data]

    if isinstance(data, str):

        # Mask email addresses
        data = re.sub(
            r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
            '[MASKED_EMAIL]',
            data
        )

        # Mask API keys
        data = re.sub(
            r'(?i)(api[_-]?key\s*[:=]\s*)[^\s,;]+',
            r'\1[MASKED_API_KEY]',
            data
        )

        # Mask common API key prefixes
        data = re.sub(
            r'\b(sk-[A-Za-z0-9_-]{8,}|AIza[A-Za-z0-9_-]{10,})\b',
            '[MASKED_API_KEY]',
            data
        )

        return data

    return data



def log_step(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens
):

    record = {
        "run_id": run_id,

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "step": step,

        "thought": mask_sensitive(thought),

        "action": action,

        "action_input": mask_sensitive(action_input),

        "observation": mask_sensitive(observation),

        "tokens": tokens
    }

    # Save JSONL record
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")

    return record


def get_run(run_id):

    records = []

    if not LOG_FILE.exists():
        print("Audit log file not found.")
        return records

    with open(LOG_FILE, "r", encoding="utf-8") as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            if record["run_id"] == run_id:
                records.append(record)

    records.sort(
        key=lambda record: record["step"]
    )

    print("\nAUDIT TRAIL")
    print("=" * 60)

    for record in records:

        print(f"\nRun ID: {record['run_id']}")
        print(f"Timestamp: {record['timestamp']}")
        print(f"Step: {record['step']}")
        print(f"Thought: {record['thought']}")
        print(f"Action: {record['action']}")
        print(f"Action Input: {record['action_input']}")
        print(f"Observation: {record['observation']}")
        print(f"Tokens: {record['tokens']}")

        print("-" * 60)

    return records
