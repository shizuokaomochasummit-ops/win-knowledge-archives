# Win Trouble Navigator — Windows collection scope

Updated: 2026-12-29

## Product scope

### Main offline search
- Windows Stop Code / Bug Check
- Windows Event ID

### Supplementary search
- Manufacturer-specific BIOS startup instructions
- Manufacturer-specific hardware diagnostic procedures
- CMD / PowerShell command reference

The existing manufacturer help and command-reference data are preserved. This scheduled collection pipeline does not collect BIOS procedures, hardware diagnostic guides, generic Win32 error-code catalogs, or NAS issue records as new knowledge candidates.

## Scheduled tasks

| Task | Japan time | Scope |
|---|---:|---|
| New candidate discovery | 09:17 and 21:17 daily | Stop Code and Windows Event ID only |
| Reinvestigation | 06:00 and 17:00 daily | Recheck rejected records first, then compare registered Windows knowledge with new official-source information |

### Reinvestigation policy
- Registered Windows knowledge: all 1,405 records are in the rotation (704 Stop Code, 404 Event ID, 297 legacy Windows issue records).
- Formal-record batch: 20 records per run.
- Rejected-data batch: up to 5 per run. Current rejected queue contains 4 records, so all 4 fit in each run.
- Newly discovered source changes create update candidates; they do not overwrite or automatically promote formal knowledge.
- Drafts are not part of the scheduled recheck. Manual audit state is not changed automatically.
- NAS data is not part of the Windows scheduled recheck.

## Scope enforcement

The scope is enforced at discovery, detail-fetch/review-queue merge, and draft creation:
- Active discovery candidates are classified as `stopcode` or `eventid` only.
- Non-target candidates are moved to reason-labelled archive fields, not silently deleted.
- NAS sources and NAS seeds were removed from scheduled discovery.
- The NAS reinvestigation workflow is manual-dispatch only; it has no schedule.
- Push-on-workflow-edit triggers were removed from the discovery/fetch/review/draft chain. The chain runs on schedule, manual dispatch, and successful upstream workflow completion.

## Preserved legacy data

- Existing formal knowledge is not deleted.
- The 109 pre-existing `windows_issue` draft IDs are preserved by `data/windows/legacy-out-of-scope-draft-ids.json`. New out-of-scope draft types are not added to the active draft queue.
- Previously collected out-of-scope discovery and review items are retained in `excludedOutOfScopeCandidates` and `excludedOutOfScopeItems` with reasons.
- Historical NAS audit records and NAS formal data remain intact; only scheduled NAS discovery/reinvestigation is disabled.

## Snapshot after scope correction

- Active discovery queue: 17 candidates (5 Stop Code, 12 Event ID); 0 NAS.
- Active review queue: 14 Event ID candidates; 0 NAS.
- Out-of-scope candidate/review records are retained in their archive arrays.

GitHub Actions validation passed after the workflow and data changes. The older push-triggered runs created during workflow editing may still be draining; future pipeline execution is schedule/manual/workflow-chain only.
