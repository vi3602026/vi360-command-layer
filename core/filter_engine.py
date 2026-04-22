def apply_filters(parsed_email, config):
    """
    Input: parsed email + client config
    Output: classification + flags
    """

    sender = parsed_email["sender"].lower()
    subject = parsed_email["subject"].lower()
    body = parsed_email["body"].lower()

    content = f"{subject} {body}"

    is_priority = False
    is_ignored = False
    tags = []

    for keyword in config.get("priority_keywords", []):
        if keyword.lower() in content:
            is_priority = True
            tags.append(keyword)

    for sender_rule in config.get("priority_senders", []):
        if sender_rule.lower() in sender:
            is_priority = True
            tags.append("priority_sender")

    for keyword in config.get("ignore_keywords", []):
        if keyword.lower() in content:
            is_ignored = True

    for sender_rule in config.get("ignore_senders", []):
        if sender_rule.lower() in sender:
            is_ignored = True

    return {
        "is_priority": is_priority,
        "is_ignored": is_ignored,
        "tags": list(set(tags))
    }
