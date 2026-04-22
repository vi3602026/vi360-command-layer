import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from report_engine import generate_report

processed_emails = [
    {
        "parsed_email": {
            "sender": "vcfirm@capital.com",
            "subject": "Funding Opportunity"
        },
        "filter_data": {
            "is_priority": True,
            "is_ignored": False
        },
        "contact_type": "investor"
    },
    {
        "parsed_email": {
            "sender": "newsletter@promo.com",
            "subject": "Weekly Deals"
        },
        "filter_data": {
            "is_priority": False,
            "is_ignored": True
        },
        "contact_type": "unknown"
    }
]

contact_summary = {
    "vcfirm@capital.com": {
        "contact_type": "investor",
        "interaction_count": 2
    },
    "newsletter@promo.com": {
        "contact_type": "unknown",
        "interaction_count": 1
    }
}

report = generate_report(processed_emails, contact_summary)

print(report)
