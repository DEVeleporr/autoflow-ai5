import json
from types import SimpleNamespace

import pytest
from test_workflow import review, upload, workspace

from agents.operations import report
from backend.db import ROOT
from backend.worker import step
from integrations.robot import execute


def test_model_suggestions_need_review(client, monkeypatch):
    from agents.invoice import extract

    fields = extract((ROOT / "sample-data/northstar.txt").read_text())
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_EXTRACT_DOCUMENTS", "true")
    monkeypatch.setattr("backend.service.complete", lambda *_: json.dumps(fields))
    inv = upload(client, "unstructured.txt", b"Northstar invoice for January").json()["id"]
    assert not step()
    assert workspace(client)["invoices"][0]["flags"] == ["Verify model extraction"]
    assert review(client, inv, "approver").status_code == 200
    assert step()


def test_report_keeps_currencies_separate():
    result = report([], [{"currency": "USD", "cents": 5}, {"currency": "GBP", "cents": 9}], [])
    assert result["posted_by_currency"] == {"USD": 5, "GBP": 9}


@pytest.mark.parametrize("state", ["Successful", "Faulted"])
def test_job_result_contract(monkeypatch, state):
    from uuid import uuid4

    job = {"id": str(uuid4()), "invoice": str(uuid4())}
    monkeypatch.setenv("ROBOT_MODE", "uipath")
    for key in ("UIPATH_FOLDER_KEY", "UIPATH_PROCESS_KEY"):
        monkeypatch.setenv(key, str(uuid4()))

    def fake(cmd, **kwargs):
        assert cmd[cmd.index("--reference") + 1] == job["id"]
        return SimpleNamespace(stdout=json.dumps({"Data": {"Jobs": [{"State": state}]}}))

    monkeypatch.setattr("integrations.robot.subprocess.run", fake)
    if state == "Successful":
        assert execute(job) == "UiPath Orchestrator"
    else:
        with pytest.raises(RuntimeError):
            execute(job)
