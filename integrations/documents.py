from email import policy
from email.parser import BytesParser
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

LIMIT = 2 * 1024 * 1024


def unpack(name, data):
    source = "Upload"
    if Path(name).suffix.lower() == ".eml":
        message = BytesParser(policy=policy.default).parsebytes(data)
        parts = list(message.iter_attachments())
        if len(parts) != 1:
            raise ValueError("Email must contain exactly one invoice attachment")
        name = parts[0].get_filename() or ""
        data = parts[0].get_payload(decode=True)
        source = "Email"
    name = Path(name.replace("\\", "/")).name[:160]
    if not data or len(data) > LIMIT:
        raise ValueError("Empty or oversized attachment")
    if name.lower().endswith(".txt"):
        content = data.decode("utf-8")
        if any(ord(c) < 32 and c not in "\r\n\t" for c in content):
            raise ValueError("Invalid text document")
    elif name.lower().endswith(".pdf") and data.startswith(b"%PDF-"):
        try:
            reader = PdfReader(BytesIO(data), strict=True)
            if reader.is_encrypted or len(reader.pages) > 20:
                raise ValueError()
            content = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError("Unreadable, encrypted or oversized PDF") from exc
    else:
        raise ValueError("Upload a UTF-8 TXT, PDF or single-attachment EML")
    return name, data, content[:80000], source
