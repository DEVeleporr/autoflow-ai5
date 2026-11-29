from collections import Counter


def report(invoices, ledger, jobs):
    """Summarize within currencies and expose operational exceptions without document text."""
    amounts = Counter()
    for entry in ledger:
        amounts[entry["currency"]] += entry["cents"]
    statuses = Counter(record["state"] for record in invoices)
    return {
        "states": dict(statuses),
        "posted_by_currency": dict(amounts),
        "exceptions": dict(Counter(flag for record in invoices for flag in record["flags"])),
        "retried_jobs": sum(job["attempts"] > 1 for job in jobs),
    }
