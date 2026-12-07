"""Replace [placeholders] in the legal pages with real values, in place.

Usage: python3 tools/fill_values.py index.html privacy/index.html

Run it after tools/build_terms.py. Add a value to VALUES as soon as it is known;
placeholders not listed here stay highlighted in yellow on the page.
Source for company details: https://www.ailab.mn/ (footer), read 2026-12-07.
"""
import re
import sys

TERMS_URL = "https://ailab-core.github.io/sagsmaa-public/"
EMAIL = '<a href="mailto:info@ailab.mn">info@ailab.mn</a>'
PHONE = '<a href="tel:+97677772210">+976 7777-2210</a>'

# Exact placeholder text (with brackets) -> replacement HTML.
VALUES = {
    # Company (English legal name as shown on ailab.mn)
    "[Company legal name]": "AILab LLC",
    # Address
    "[address]": "IC Tower #1102, Paris St 42, Sükhbaatar District",
    "[хаяг]": "Сүхбаатар дүүрэг, Парисын гудамж 42, IC Tower, 1102 тоот",
    # Contact
    "[contact email]": EMAIL,
    "[холбоо барих и-мэйл]": EMAIL,
    # This site
    "[terms URL]": f'<a href="{TERMS_URL}">{TERMS_URL}</a>',
    "[нөхцөлийн холбоос]": f'<a href="{TERMS_URL}">{TERMS_URL}</a>',
}

PHONE_ROWS = {
    "<li><strong>И-мэйл:</strong> ": f"<li><strong>Утас:</strong> {PHONE}</li>",
    "<li><strong>Email:</strong> ": f"<li><strong>Phone:</strong> {PHONE}</li>",
}


def fill(html):
    for key, value in VALUES.items():
        html = html.replace(f'<span class="ph">{key}</span>', value)
    # Add a phone row after each contact-list email row (once).
    for email_row, phone_row in PHONE_ROWS.items():
        if phone_row in html:
            continue
        html = re.sub(
            "(" + re.escape(email_row) + r".*?</li>)",
            lambda m: m.group(1) + "\n" + phone_row,
            html,
        )
    return html


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            before = f.read()
        after = fill(before)
        with open(path, "w", encoding="utf-8") as f:
            f.write(after)
        left = sorted(set(re.findall(r'class="ph">(\[[^\]]+\])', after)))
        print(f"{path}: {len(left)} placeholders left")
