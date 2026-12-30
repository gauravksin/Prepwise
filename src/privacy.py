import re

EMAIL_PATTERN = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+')
LINK_PATTERN = re.compile(
    r'(?:https?://|www\.)\S+|\b(?:linkedin|github)\.com/\S+', re.IGNORECASE
)

# Matches +49/0049-style numbers from any country, and local numbers starting with 0.
PHONE_PATTERN = re.compile(
    r"""
    (?<!\w)(?<!\d[./-])                                  # not inside a number or date
    (?!\d{1,2}[ ./–-]+(?:19|20)\d{2}\b)                  # skip 01.2019
    (?!\d{1,2}[./-]\d{1,2}[./-](?:\d{4}|\d{2})(?![./-]?\d))  # skip 01.04.2019
    \(?
    (?:(?:\+|00)[1-9]|0)                                 # +49, 0049 or 0
    (?:[ \t\xa0()./–-]{0,3}\d){8,13}                     # remaining digits
    (?!\d)
    """,
    re.VERBOSE,
)


def redact_contact_details(text: str) -> str:
    """Replace contact details in CV text with placeholders."""
    text = EMAIL_PATTERN.sub('[email removed]', text)
    text = LINK_PATTERN.sub('[link removed]', text)
    return PHONE_PATTERN.sub('[phone removed]', text)


def redact_name(text: str, name: str) -> str:
    """Replace the full name, and each part of it, with a placeholder."""
    parts = name.split()
    if not parts:
        return text
    # Short parts such as "de" are only removed as part of the full name.
    long_parts = [re.escape(part) for part in parts if len(part) > 2]
    full_name = r'\s+'.join(re.escape(part) for part in parts)
    options = '|'.join([full_name, *long_parts])
    return re.sub(rf'(?<!\w)(?:{options})(?!\w)', '[name removed]', text, flags=re.IGNORECASE)
