from datetime import datetime, timezone


def generate_report(processed_emails, contact_summary):

    high_priority = []
    action_required = []
    repeat_engagements = []
    ignored_count = 0

    for item in processed_emails:
        email = item["parsed_email"]
        filters = item["filter_data"]

        sender = email["sender"]
        subject = email["subject"]

        contact_info = contact_summary.get(sender, {})
        interaction_count = contact_info.get("interaction_count", 0)
        status = contact_info.get("status", "new")

        if filters["is_priority"] and not filters["is_ignored"]:
            high_priority.append(f"{sender} — {subject}")

        if status == "follow_up":
            action_required.append(
                f"{sender} ({interaction_count} interactions)"
            )

        if interaction_count > 1:
            repeat_engagements.append(
                f"{sender} — {interaction_count} total interactions"
            )

        if filters["is_ignored"]:
            ignored_count += 1

    action_required = list(set(action_required))
    repeat_engagements = list(set(repeat_engagements))

    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    report = "\n================ VI360 DAILY BRIEF ================\n"
    report += f"\nDate: {date_str}\n"

    report += "\nHIGH PRIORITY COMMUNICATIONS:\n"
    if high_priority:
        for item in high_priority:
            report += f"- {item}\n"
    else:
        report += "- No high-priority messages detected\n"

    report += "\nACTION REQUIRED:\n"
    if action_required:
        report += "Follow-up recommended:\n"
        for item in action_required:
            report += f"- {item}\n"
    else:
        report += "- No immediate follow-ups required\n"

    report += "\nREPEAT ENGAGEMENTS:\n"
    if repeat_engagements:
        for item in repeat_engagements:
            report += f"- {item}\n"
    else:
        report += "- No repeat engagement activity\n"

    report += "\nSYSTEM FILTERING SUMMARY:\n"
    report += f"- {ignored_count} low-value messages filtered out\n"

    report += "\n==================================================\n"

    return report
