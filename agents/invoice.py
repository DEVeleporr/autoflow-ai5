"""Rules work with integer minor units. Only USD, EUR and GBP are supported."""

import re
from datetime import date
from decimal import Decimal

FIELDS = ("number", "vendor", "issued", "currency", "po", "tax", "total")
LABELS = {
    "invoice number": "number",
    "vendor": "vendor",
    "date": "issued",
    "currency": "currency",
    "purchase order": "po",
    "tax": "tax",
    "total": "total",
}


def extract(content):
    fields = dict.fromkeys(FIELDS, "")
    for line in content.splitlines():
        label, sep, value = line.partition(":")
        if sep and (key := LABELS.get(label.lower().strip())):
            fields[key] = value.strip()[:160]
    return fields


def money(value):
    if not re.fullmatch(r"\d{1,10}(?:\.\d{1,2})?", value):
        return -1
    return int(Decimal(value) * 100)


def classify(fields):
    return "invoice" if fields["number"] and fields["vendor"] else "unclassified"


def validate(fields):
    flags = []
    if classify(fields) != "invoice" or not all(fields.values()):
        flags.append("Incomplete invoice")
    try:
        if date.fromisoformat(fields["issued"]) > date.today():
            flags.append("Future invoice date")
    except ValueError:
        flags.append("Invalid invoice date")
    total, tax = money(fields["total"]), money(fields["tax"])
    if total <= 0 or tax < 0 or tax > total or fields["currency"] not in {"USD", "EUR", "GBP"}:
        flags.append("Invalid amounts or currency")
    return flags


def anomalies(fields, order):
    flags = []
    if not order or (order["vendor"], order["currency"], order["cents"]) != (
        fields["vendor"],
        fields["currency"],
        money(fields["total"]),
    ):
        flags.append("Purchase order mismatch")
    if money(fields["total"]) >= 1000000:
        flags.append("High value")
    return flags


def recommend(flags):
    if any(f not in {"High value", "Verify model extraction"} for f in flags):
        return "Investigate the flagged fields against the source and purchase order. Reject and request a corrected invoice."
    if flags:
        return "An independent approver must verify the purchase before posting."
    return "Matched to an authorized purchase order. Ready for simulated posting."
