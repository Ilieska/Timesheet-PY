from email_validator import EmailNotValidError, validate_email


def normalize_email(value: str) -> str:

    cleaned_value = value.strip()

    if not cleaned_value.isascii():
        raise ValueError("Invalid email format: Only ASCII characters are allowed")

    try:
        normalized = validate_email(
            value.strip(),
            check_deliverability=False,
        ).normalized
    except EmailNotValidError as exc:
        raise ValueError("Invalid email format") from exc

    return normalized.lower()


def normalize_optional_email(value: str | None) -> str | None:
    if value is None:
        return None

    return normalize_email(value)
