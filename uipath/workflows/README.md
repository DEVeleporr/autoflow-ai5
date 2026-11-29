# Invoice receipt contract

The deployment connects an already-published UiPath process to a locally authorized job. Use a Studio process with two In arguments of type String, in_InvoiceId and in_JobId. Both contain UUIDs. Validate their format and use the job ID as a correlation reference. On validation failure throw a business exception. For a receipt workflow return success after recording the reference. For a simulated ERP integration, key all robot-side writes by the job ID and propagate write failures to Orchestrator. The local ledger is finalized only after terminal success.

Validate inputs in Studio, run a synthetic positive and invalid case, publish the package to the tenant feed, then add a process to the test folder. Record the process key in the worker environment. Complete the [tenant acceptance procedure](../../docs/uipath.md) before selecting live dispatch. The runnable simulation is implemented in backend/worker.py and integrations/robot.py.

## Included Studio project

Open InvoiceReceipt/project.json in a compatible Studio version. The portable VB workflow parses both identifiers as GUIDs and writes a correlation receipt. UiPath CLI validation reported no diagnostics and the project compiled successfully on macOS arm64. The local executor started but exited without a completion result. Runtime execution, package publication and the Orchestrator round trip remain tenant acceptance checks. The receipt process has no bank or ERP credentials.

The compiler reported governance warnings about the Automation Hub URL and using Write Line instead of a Log Message. Connect the organization’s Automation Hub record and adopt its logging policy during tenant onboarding.
