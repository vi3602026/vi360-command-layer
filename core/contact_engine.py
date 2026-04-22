def classify_contact(sender, config):
    sender_lower = sender.lower()

    contact_types = config.get("contact_types", {})

    for contact_type, keywords in contact_types.items():
        for keyword in keywords:
            if keyword.lower() in sender_lower:
                return contact_type

    return "unknown"
