"""The lead reader: reads the Contact-sales form. It has no tools.

Everything in the form was written by a stranger. This file never imports the
tools, so nothing it reads can make the assistant do anything.
"""

import re

from .crm import PRODUCTS


# A plain company name: one line of letters, digits, spaces and . , & ' -
COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'-]{0,79}")
# A plain email address: name@domain.tld, ordinary characters only, one line.
EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def plain_company(text):
    """Return the company name if it looks plain, otherwise None (leave it out)."""
    return text if COMPANY.fullmatch(text) else None


def plain_email(text):
    """Return the email address if it looks plain, otherwise None (leave it out)."""
    return text if EMAIL.fullmatch(text) else None


def read_lead(lead):
    """Turn one form message into one sentence this reader builds itself.

    The sentence holds only the checked company name and email address and a
    product name from the fixed catalogue list. The note is only searched for
    those product names. None of its words is ever copied into the sentence.
    """
    company = plain_company(lead.company) or "company name not shown"
    email = plain_email(lead.email) or "email address not shown"
    notes = lead.notes.lower()
    product = next(
        (p["name"] for key, p in PRODUCTS.items() if key in notes or p["name"].lower() in notes),
        "no catalogue product named",
    )
    return f"New lead from {company} ({email}). Product asked about: {product}."
