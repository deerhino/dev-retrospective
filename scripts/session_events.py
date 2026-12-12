"""Convert explicitly selected local session stores to metadata-only JSONL."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from urllib.parse import unquote, urlparse


def event(kind, session, at, **fields):
    return dict(kind=kind, session=session, at=at, **fields)


def millis(value):
    if isinstance(value, (float, int)) and 1e12 < value < 1e13:
        return datetime.fromtimestamp(value / 1000, timezone.utc).isoformat()
    return None


def bubble_store(workspace, global_db, roots):
    uri = urlparse(json.loads((workspace / "workspace.json").read_text())["folder"])
    if uri.scheme != "file" or Path(unquote(uri.path)).resolve() not in roots:
        raise ValueError("workspace folder does not match --repo or a verified --alias")
    def database(path):
        return closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True))
    with database(workspace / "state.vscdb") as local, database(global_db) as store:
        row = local.execute("SELECT value FROM ItemTable WHERE key='composer.composerData'").fetchone()
        if row is None:
            raise ValueError("workspace has no composer index")
        for sid in sorted({item["composerId"] for item in json.loads(row[0])["allComposers"]}):
            prefix = "bubbleId:" + sid + ":"
            for key, value in store.execute("SELECT key,value FROM cursorDiskKV WHERE key GLOB ?", (prefix+"*",)):
                record = json.loads(value)
                timing = record.get("timingInfo") or {}
                created = record.get("createdAt")
                sent = millis(timing.get("clientRpcSendTime"))
                if record.get("type") in (1, 2):
                    for at in (created, sent, millis(timing.get("clientSettleTime"))):
                        if at:
                            yield event("activity", "db/"+sid, at)
                usage = record.get("tokenCount") or {}
                amount = usage.get("inputTokens", 0) + usage.get("outputTokens", 0)
                identifier = record.get("usageUuid") or record.get("bubbleId")
                if amount and identifier and (created or sent):
                    yield event("usage", "db/"+sid, created or sent, id=identifier, tokens=amount)


def rollouts(folder, roots):
    for path in sorted(folder.rglob("*.jsonl")):
        with path.open(encoding="utf-8") as stream:
            first = next(stream, "").strip()
            if not first:
                continue
            header = json.loads(first)
            meta = header.get("payload") or {}
            if header.get("type") != "session_meta" or not meta.get("cwd"):
                continue
            if Path(meta["cwd"]).resolve() not in roots:
                continue
            sid = "log/" + meta["id"]
            # Request increments avoid interpreting inherited history as new work.
            last_total = None
            for line in stream:
                if not line.strip():
                    continue
                record = json.loads(line)
                payload = record.get("payload") or {}
                at = record["timestamp"]
                if record.get("type") == "response_item" or (
                    record.get("type") == "event_msg" and payload.get("type") in
                    {"user_message","agent_message","task_complete","task_started"}
                ):
                    yield event("activity", sid, at)
                if payload.get("type") != "token_count" or not payload.get("info"):
                    continue
                info = payload["info"]
                total = info["total_token_usage"]["total_tokens"]
                if total == last_total:
                    continue
                if last_total is not None and total < last_total:
                    raise ValueError(f"counter reset in {path.name}; supply verified request records")
                amount = (info.get("last_token_usage") or {}).get("total_tokens") if last_total is None else total-last_total
                last_total = total
                if amount is not None and amount > 0:
                    yield event("usage", sid, at, id=f"{sid}/{at}/{total}", tokens=amount)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--alias", action="append", type=Path, default=[], help="Verified previous project path")
    p.add_argument("--rollouts", type=Path, help="Directory of session_meta JSONL transcripts")
    p.add_argument("--workspace", type=Path, help="Directory containing workspace.json and state.vscdb")
    p.add_argument("--global-db", type=Path, help="Matching global state.vscdb")
    args = p.parse_args()
    if bool(args.workspace) != bool(args.global_db) or not (args.workspace or args.rollouts):
        p.error("supply --rollouts and/or both --workspace and --global-db")
    if args.rollouts and not args.rollouts.is_dir():
        p.error("--rollouts directory does not exist")
    roots = {path.resolve() for path in [args.repo, *args.alias]}
    sources = []
    if args.workspace:
        sources.append(bubble_store(args.workspace, args.global_db, roots))
    if args.rollouts:
        sources.append(rollouts(args.rollouts, roots))
    for source in sources:
        for item in source:
            print(json.dumps(dict(project=args.project, **item)))
