import json

from core.email_engine import fetch_emails, get_gmail_service, send_email_report
from core.parser_engine import parse_email
from core.filter_engine import apply_filters
from core.contact_engine import classify_contact
from core.storage_engine import initialize_db, save_email, upsert_contact, get_connection
from core.report_engine import generate_report


def load_config():
    with open("clients/altin/config.json") as f:
        return json.load(f)


def get_contact_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT email, contact_type, interaction_count, status FROM contacts")
    rows = cursor.fetchall()

    conn.close()

    summary = {}
    for row in rows:
        summary[row[0]] = {
            "contact_type": row[1],
            "interaction_count": row[2],
            "status": row[3]
        }

    return summary


def run_pipeline(raw_emails, config):
    processed_emails = []

    for raw_email in raw_emails:
        parsed = parse_email(raw_email)
        filtered = apply_filters(parsed, config)
        contact_type = classify_contact(parsed["sender"], config)

        save_email(parsed, filtered)
        upsert_contact(parsed["sender"], contact_type, parsed["timestamp"])

        processed_emails.append({
            "parsed_email": parsed,
            "filter_data": filtered,
            "contact_type": contact_type
        })

    contact_summary = get_contact_summary()

    report = generate_report(processed_emails, contact_summary)

    print(report)

    return report


def main():
    print("\nVI360 Command Layer Starting...\n")

    config = load_config()

    initialize_db()

    try:
        print("Attempting to fetch live Gmail data...\n")

        raw_emails = fetch_emails(max_results=20)

        if not raw_emails:
            raise Exception("No emails returned")

    except Exception as e:
        print(f"Live fetch failed: {e}")
        print("Falling back to mock data...\n")

        raw_emails = [
            {
                "internalDate": "123456789",
                "payload": {
                    "headers": [
                        {"name": "From", "value": "vcfirm@capital.com"},
                        {"name": "Subject", "value": "Funding Opportunity"}
                    ],
                    "body": {
                        "data": "We are interested in investing in your biotech company."
                    }
                }
            },
            {
                "internalDate": "987654321",
                "payload": {
                    "headers": [
                        {"name": "From", "value": "newsletter@promo.com"},
                        {"name": "Subject", "value": "Weekly Deals"}
                    ],
                    "body": {
                        "data": "Check out our latest offers."
                    }
                }
            }
        ]

    report = run_pipeline(raw_emails, config)

    try:
        service = get_gmail_service()
        send_email_report(service, report, "suemckinney@altinbiosciences.com")
    except Exception as e:
        print(f"Report delivery failed: {e}")


if __name__ == "__main__":
    main()
