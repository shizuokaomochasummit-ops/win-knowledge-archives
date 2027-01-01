#!/usr/bin/env python3
"""Reusable WTN temporary workbench: append one audited reconciliation batch."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path.cwd()
WORK = Path(os.environ["WTN_WORKSPACE"])
LEDGER_REL = "data/windows/virtual-reconciliation-ledger-2026-12-31.json"
FORMAL_REL = "data/windows/knowledge.json"
DRAFT_REL = "data/windows/knowledge-drafts.json"

def load_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def dump_json(path, value):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def git_blob_sha(path):
    import subprocess
    return subprocess.check_output(["git", "rev-parse", f"HEAD:{path}"], text=True).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--operation", required=True, choices=["append-reconciliation-batch"])
    ap.add_argument("--batch-file", required=True)
    ap.add_argument("--expected-ledger-batches", type=int, required=True)
    ap.add_argument("--expected-batch-id", required=True)
    args = ap.parse_args()
    batch_rel = Path(args.batch_file)
    if batch_rel.is_absolute() or ".." in batch_rel.parts or not str(batch_rel).startswith("data/windows/virtual-reconciliation-batch-") or batch_rel.suffix != ".json":
        raise SystemExit("batch file must be an approved standalone reconciliation JSON under data/windows")

    WORK.mkdir(parents=True, exist_ok=False)
    source = WORK / "source"
    output = WORK / "output"
    source.mkdir()
    output.mkdir()

    for rel in (LEDGER_REL, FORMAL_REL, DRAFT_REL, args.batch_file):
        dest = source / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dest)

    ledger_path = source / LEDGER_REL
    formal_path = source / FORMAL_REL
    draft_path = source / DRAFT_REL
    batch_path = source / args.batch_file

    original_formal_hash = sha256(formal_path)
    original_draft_hash = sha256(draft_path)
    formal_blob = git_blob_sha(FORMAL_REL)
    draft_blob = git_blob_sha(DRAFT_REL)

    ledger = load_json(ledger_path)
    batch = load_json(batch_path)

    if batch.get("batchId") != args.expected_batch_id:
        raise SystemExit("batchId mismatch")
    if len(batch.get("records", [])) != 10 or batch.get("outcome", {}).get("parentKeyCount") != 10:
        raise SystemExit("batch must contain exactly 10 parent-key records")
    if batch.get("outcome", {}).get("formalAndDraftModified") is not False:
        raise SystemExit("batch safety flag is not false")
    if batch.get("outcome", {}).get("deleted") != 0 or batch.get("outcome", {}).get("promoted") != 0:
        raise SystemExit("batch indicates destructive source changes")
    snap = batch.get("sourceSnapshot", {})
    if snap.get("formalSha") != formal_blob or snap.get("draftSha") != draft_blob:
        raise SystemExit("formal/draft source SHA mismatch; refusing to append")
    if sha256(formal_path) != original_formal_hash or sha256(draft_path) != original_draft_hash:
        raise SystemExit("source copy integrity check failed")

    batches = ledger.get("reconciliationBatches")
    if not isinstance(batches, list):
        raise SystemExit("ledger reconciliationBatches is not an array")
    if len(batches) != args.expected_ledger_batches:
        raise SystemExit(f"unexpected ledger batch count: {len(batches)}")
    if any(x.get("batchId") == args.expected_batch_id for x in batches):
        raise SystemExit("batch already exists in integrated ledger; refusing duplicate append")

    batches.append(batch)
    ledger["updatedAt"] = dt.datetime.now(dt.timezone.utc).date().isoformat()
    ledger_out = output / Path(LEDGER_REL).name
    dump_json(ledger_out, ledger)

    # Re-open the serialized result and verify the exact append and invariants.
    checked = load_json(ledger_out)
    if len(checked["reconciliationBatches"]) != args.expected_ledger_batches + 1:
        raise SystemExit("post-write batch count verification failed")
    if checked["reconciliationBatches"][-1].get("batchId") != args.expected_batch_id:
        raise SystemExit("post-write tail batch verification failed")
    appended = checked["reconciliationBatches"][-1]
    if len(appended.get("records", [])) != 10:
        raise SystemExit("post-write parent key count verification failed")
    if sha256(formal_path) != original_formal_hash or sha256(draft_path) != original_draft_hash:
        raise SystemExit("formal/draft changed during workbench processing")

    target = ROOT / LEDGER_REL
    shutil.copy2(ledger_out, target)
    print(json.dumps({
        "operation": args.operation,
        "batchId": args.expected_batch_id,
        "previousBatchCount": args.expected_ledger_batches,
        "newBatchCount": len(checked["reconciliationBatches"]),
        "parentKeyCount": len(appended["records"]),
        "sourceBranchCount": appended.get("outcome", {}).get("sourceBranchCount"),
        "formalBranchCount": appended.get("outcome", {}).get("formalBranchCount"),
        "draftBranchCount": appended.get("outcome", {}).get("draftBranchCount"),
        "formalBlobSha": formal_blob,
        "draftBlobSha": draft_blob,
        "formalDraftUnchanged": True,
        "outputBytes": target.stat().st_size
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
