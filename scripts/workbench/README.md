# Win Trouble Navigator Workbench

A reusable, isolated GitHub Actions workbench for repository maintenance tasks.

## Design

- Work files are copied into a run-specific directory under GitHub Actions `RUNNER_TEMP`.
- Operations work on copies, validate the result, and write only explicitly approved output paths.
- The workbench is serialized with a concurrency group to avoid overlapping writes.
- The temporary workspace is removed by an EXIT trap, including failed runs.
- Original knowledge files are protected by hash checks and a Git diff guard.
- Durable outputs and audit evidence stay in their designated repository paths; temporary inputs and intermediate files do not.

## Current operation

`append-reconciliation-batch` appends one existing standalone batch JSON to the integrated Stop Code reconciliation ledger.

The handler refuses to run unless:
- the expected ledger batch count matches;
- the batch ID matches and is not already present;
- the batch contains exactly 10 parent-key records;
- the batch explicitly records that formal and draft data were not modified;
- formal and draft Git blob SHAs match the batch's source snapshot.

After serialization it reopens the output and verifies the new count and final batch ID. The workflow then checks that formal knowledge and draft knowledge have no Git diff, and commits only the integrated ledger.

## Run

Open **Actions → Reusable Workbench → Run workflow**. For the pending batch 131–140 integration, use:

- operation: `append-reconciliation-batch`
- batch file: `data/windows/virtual-reconciliation-batch-131-140.json`
- expected batch ID: `STOP-CONSOLIDATION-BATCH-131-140`
- expected ledger batch count: `166`

New workbench operations should be implemented as separate validated handlers. Do not add generic arbitrary-file write access; each handler must declare its inputs, allowed outputs, source protections, validation, and cleanup behavior.
