
import csv
import re

CSV_FILE = "data/prospects.csv"

REQUIRED_FIELDS = [
    "company",
    "contact_name",
    "email",
    "industry",
    "size"
]

EMAIL_PATTERN = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"


def read_prospects():

    valid_prospects = []
    invalid_rows = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):

            errors = []

            # Validate required fields
            for field in REQUIRED_FIELDS:

                if not row.get(field) or not row[field].strip():
                    errors.append(f"Missing {field}")

            # Validate email
            email = row.get("email", "").strip()

            if email and not re.match(EMAIL_PATTERN, email):
                errors.append("Invalid email")

            # Separate valid and invalid rows
            if errors:

                invalid_rows.append({
                    "row": row_number,
                    "data": row,
                    "errors": errors
                })

            else:
                valid_prospects.append(row)

    # Print summary
    print(
        f"Loaded {len(valid_prospects)} prospects "
        f"({len(invalid_rows)} invalid row skipped)"
    )

    # Print invalid rows
    if invalid_rows:

        print("\nInvalid rows:")

        for item in invalid_rows:

            print(
                f"Row {item['row']}: "
                f"{item['data']} -> "
                f"{', '.join(item['errors'])}"
            )

    return valid_prospects
