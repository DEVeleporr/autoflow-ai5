import os

import httpx


def advise(question, summary):
    provider = os.getenv("AI_PROVIDER", "rules")
    context = f"Operations snapshot: {summary}. Answer briefly using only these counts. You have no tools or authority."
    if provider == "rules":
        return f"{summary}. Review invoices flagged for investigation in Approvals. Check escalated jobs against the audit trail before intervening."
    return complete(context, question)


def complete(context, question):
    provider = os.environ["AI_PROVIDER"]
    model = os.environ["AI_MODEL"]
    if provider == "openai":
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            timeout=25,
            headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
            json={
                "model": model,
                "messages": [{"role": "system", "content": context}, {"role": "user", "content": question}],
            },
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    if provider == "gemini":
        import re

        if not re.fullmatch(r"[\w.-]+", model):
            raise ValueError("Invalid model")
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
            timeout=25,
            json={
                "systemInstruction": {"parts": [{"text": context}]},
                "contents": [{"parts": [{"text": question}]}],
            },
        )
        response.raise_for_status()
        return response.json()["candidates"][0]["content"]["parts"][0]["text"]
    raise ValueError("Unknown provider")
