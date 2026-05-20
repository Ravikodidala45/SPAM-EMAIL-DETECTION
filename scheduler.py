"""
scheduler.py — auto-delete spam messages older than 30 days.

Run manually :  python -m src.scheduler
Run daily    :  add a cron job:
                0 2 * * * cd /path/to/project && source venv/bin/activate && python -m src.scheduler
"""

import json
import os
from datetime import datetime
from pathlib import Path

LOG_FILE    = 'data/spam_log.json'
SPAM_FOLDER = 'data/spam_folder'
DELETE_LOG  = 'data/delete_log.json'

def _load_json(path, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default

def _save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

def run_cleanup(dry_run: bool = False) -> dict:
    """
    Check spam_log.json and delete any message whose delete_on date
    has passed. Returns a summary dict.
    """
    log        = _load_json(LOG_FILE, {"messages": []})
    delete_log = _load_json(DELETE_LOG, {"deleted": []})
    today      = datetime.utcnow().date()

    to_delete  = []
    to_keep    = []

    for entry in log['messages']:
        try:
            delete_on = datetime.strptime(entry['delete_on'], '%Y-%m-%d').date()
        except (KeyError, ValueError):
            to_keep.append(entry)
            continue

        if delete_on <= today and entry.get('status') == 'pending_delete':
            to_delete.append(entry)
        else:
            to_keep.append(entry)

    deleted_count = 0
    for entry in to_delete:
        msg_id    = entry['id']
        spam_file = Path(SPAM_FOLDER) / f"{msg_id}.txt"

        if dry_run:
            print(f"[scheduler] DRY-RUN — would delete: {msg_id}  (from {entry.get('sender')})")
        else:
            # Delete the file from spam folder
            if spam_file.exists():
                spam_file.unlink()

            # Record the deletion
            delete_log['deleted'].append({
                "id"         : msg_id,
                "sender"     : entry.get('sender'),
                "subject"    : entry.get('subject'),
                "moved_on"   : entry.get('moved_to_spam'),
                "deleted_on" : today.strftime('%Y-%m-%d'),
            })
            deleted_count += 1
            print(f"[scheduler] 🗑️  Deleted: {msg_id}  |  from: {entry.get('sender')}")

    if not dry_run:
        # Update log — mark deleted entries, keep the rest
        log['messages'] = to_keep
        _save_json(LOG_FILE, log)
        _save_json(DELETE_LOG, delete_log)

    summary = {
        "date"       : today.strftime('%Y-%m-%d'),
        "checked"    : len(log['messages']) + len(to_delete),
        "deleted"    : deleted_count if not dry_run else len(to_delete),
        "remaining"  : len(to_keep),
        "dry_run"    : dry_run,
    }

    print(f"\n[scheduler] ✅ Cleanup complete — "
          f"deleted={summary['deleted']}  remaining={summary['remaining']}")
    return summary

def get_pending_deletes() -> list:
    """Return messages that are still within their 30-day window."""
    log   = _load_json(LOG_FILE, {"messages": []})
    today = datetime.utcnow().date()
    return [
        m for m in log['messages']
        if datetime.strptime(m['delete_on'], '%Y-%m-%d').date() > today
    ]

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Spam auto-delete scheduler')
    parser.add_argument('--dry-run', action='store_true', help='Preview without deleting')
    args = parser.parse_args()
    run_cleanup(dry_run=args.dry_run)
