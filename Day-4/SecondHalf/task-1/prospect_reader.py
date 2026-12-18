
import csv
import re

CSV_FILE = "data/prospects.csv"

REQUIRED_FIELDS = [
    "company", "contact_name", "email", "industry", "size"
]

EMAIL_PATTERN = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"


def read_prospects():
    valid_prospects = []
    invalid_rows = []

    with open(CSV_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):
            errors = []

            for field in REQUIRED_FIELDS:
                if not row.get(field) or not row[field].strip():
                    errors.append(f"Missing {field}")

            email = row.get("email", "").strip()

            if email and not re.match(EMAIL_PATTERN, email):
                errors.append("Invalid email")

            if errors:
                invalid_rows.append((row_number, errors))
            else:
                valid_prospects.append(row)

    print(
        f"Loaded {len(valid_prospects)} prospects "
        f"({len(invalid_rows)} invalid row skipped)"
    )

    for row_number, errors in invalid_rows:
        print(f"Invalid row {row_number}: {errors}")

    return valid_prospects
