# Invoice receipt contract

The deployment connects an already-published UiPath process to a locally authorized job. Use a Studio process with two In arguments of type String, in_InvoiceId and in_JobId. Both contain UUIDs. Validate their format and use the job ID as a correlation reference. On validation failure throw a business exception. For a receipt workflow return success after recording the reference. For a simulated ERP integration, key all robot-side writes by the job ID and propagate write failures to Orchestrator. The local ledger is finalized only after terminal success.

Validate inputs in Studio, run a synthetic positive and invalid case, publish the package to the tenant feed, then add a process to the test folder. Record the process key in the worker environment. Complete the [tenant acceptance procedure](../../docs/uipath.md) before selecting live dispatch. The runnable simulation is implemented in backend/worker.py and integrations/robot.py.
