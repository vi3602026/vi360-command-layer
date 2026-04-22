import sys
import os
import json

sys.path.insert(0, os.path.dirname(__file__))

from parser_engine import parse_email
from filter_engine import apply_filters
from contact_engine import classify_contact
from storage_engine import initialize_db, save_email, upsert_contact

config_path = os.path.join(os.path.dirname(__file__), "..", "clients", "altin", "config.json")

with open(config_path) as f:
    config = json.load(f)

initialize_db()

mock_email = {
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
}

parsed = parse_email(mock_email)
filtered = apply_filters(parsed, config)

contact_type = classify_contact(parsed["sender"], config)

save_email(parsed, filtered)
upsert_contact(parsed["sender"], contact_type, parsed["timestamp"])

print("\nParsed Email:\n", parsed)
print("\nFilter Result:\n", filtered)
print("\nContact Type:\n", contact_type)
print("\nStored successfully in database.")
