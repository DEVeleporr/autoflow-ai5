import json
import os
import subprocess
from uuid import UUID


def execute(job):
    """Only return after a confirmed successful execution. Ambiguity requires reconciliation."""
    mode = os.getenv("ROBOT_MODE", "simulation")
    if mode == "simulation":
        return "Local robot"
    if mode != "uipath":
        raise ValueError("Invalid robot mode")
    process = str(UUID(os.environ["UIPATH_PROCESS_KEY"]))
    folder = str(UUID(os.environ["UIPATH_FOLDER_KEY"]))
    command = [
        "uip",
        "or",
        "jobs",
        "start",
        process,
        "--folder-key",
        folder,
        "--reference",
        job["id"],
        "--input-arguments",
        json.dumps({"in_InvoiceId": job["invoice"], "in_JobId": job["id"]}),
        "--wait-for-completion",
        "--timeout",
        "240",
        "--no-download",
        "--output",
        "json",
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=280, check=True)
    data = json.loads(result.stdout)["Data"]
    if isinstance(data, dict) and "Jobs" in data:
        data = data["Jobs"]
    records = data if isinstance(data, list) else [data]
    if len(records) != 1 or records[0].get("State", records[0].get("state")) != "Successful":
        raise RuntimeError("Verify the reference in Orchestrator")
    return "UiPath Orchestrator"
