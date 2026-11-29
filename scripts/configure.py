"""Run from the repository root. Preserve existing settings."""

import os
import secrets
from pathlib import Path

with os.fdopen(os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
    template = Path(".env.example").read_text()
    file.write(
        template.replace("GENERATE_JWT_SECRET", secrets.token_hex(32)).replace(
            "GENERATE_DB_PASSWORD", secrets.token_hex(24)
        )
    )
print("Created .env")
