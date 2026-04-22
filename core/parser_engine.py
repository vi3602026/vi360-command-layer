def parse_email(raw_email):
    """
    Input: raw Gmail API message object
    Output: normalized email dictionary
    """

    headers = raw_email.get("payload", {}).get("headers", [])

    sender = ""
    subject = ""
    timestamp = raw_email.get("internalDate", "")

    for header in headers:
        if header["name"] == "From":
            sender = header["value"]
        elif header["name"] == "Subject":
            subject = header["value"]

    body = ""

    if "parts" in raw_email.get("payload", {}):
        parts = raw_email["payload"]["parts"]
        for part in parts:
            if part.get("mimeType") == "text/plain":
                body = part.get("body", {}).get("data", "")
                break
    else:
        body = raw_email.get("payload", {}).get("body", {}).get("data", "")

    return {
        "sender": sender,
        "subject": subject,
        "body": body,
        "timestamp": timestamp
    }
