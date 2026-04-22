import sys
import os
import json

sys.path.insert(0, os.path.dirname(__file__))

from parser_engine import parse_email
from filter_engine import apply_filters

config_path = os.path.join(os.path.dirname(__file__), "..", "clients", "altin", "config.json")

with open(config_path) as f:
    config = json.load(f)

mock_email = {
    "internalDate": "123456789",
    "payload": {
        "headers": [
            {"name": "From", "value": "vcfirm@example.com"},
            {"name": "Subject", "value": "Investment Opportunity"}
        ],
        "body": {
            "data": "We would like to discuss funding your biotech venture."
        }
    }
}

parsed = parse_email(mock_email)
filtered = apply_filters(parsed, config)

print("\nParsed Email:\n", parsed)
print("\nFilter Result:\n", filtered)
