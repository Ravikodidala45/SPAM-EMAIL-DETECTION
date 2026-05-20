import json
import os
import shutil
from datetime import datetime, timedelta
from pathlib import Path

SPAM_FOLDER   = 'data/spam_folder'
BLOCKED_FILE  = 'data/blocked_senders.json'
LOG_FILE      = 'data/spam_log.json'
DELETE_AFTER_DAYS = 30

# ── helpers ──────────────────────────────────────────────────────────────────

def _load_json(path: str, default):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return default

def _save_json(path: str, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)

# ── block sender ─────────────────────────────────────────────────────────────

def block_sender(sender: str) -> bool:
    """Add a sender to the blocked list. Returns True if newly blocked."""
    blocked = _load_json(BLOCKED_FILE, {"blocked": []})
    if sender in blocked['blocked']:
        print(f"[actions] {sender} already blocked.")
        return False
    blocked['blocked'].append(sender)
    _save_json(BLOCKED_FILE, blocked)
    print(f"[actions] 🚫 Blocked sender: {sender}")
    return True

def is_blocked(sender: str) -> bool:
    blocked = _load_json(BLOCKED_FILE, {"blocked": []})
    return sender in blocked['blocked']

def unblock_sender(sender: str) -> bool:
    blocked = _load_json(BLOCKED_FILE, {"blocked": []})
    if sender not in blocked['blocked']:
        return False
    blocked['blocked'].remove(sender)
    _save_json(BLOCKED_FILE, blocked)
    print(f"[actions] ✅ Unblocked: {sender}")
    return True

# ── move to spam folder ───────────────────────────────────────────────────────

def move_to_spam(message: dict) -> str:
    """
    Log the message to spam_log.json and save a copy in the spam folder.
    Returns the generated message ID.
    """
    os.makedirs(SPAM_FOLDER, exist_ok=True)
    log        = _load_json(LOG_FILE, {"messages": []})
    now        = datetime.utcnow()
    msg_id     = f"msg_{now.strftime('%Y%m%d%H%M%S%f')}"
    delete_on  = (now + timedelta(days=DELETE_AFTER_DAYS)).strftime('%Y-%m-%d')

    entry = {
        "id"            : msg_id,
        "sender"        : message.get('sender', 'unknown'),
        "subject"       : message.get('subject', ''),
        "body_preview"  : message.get('text', '')[:120],
        "source"        : message.get('source', 'email'),   # email | sms | social
        "received_at"   : now.strftime('%Y-%m-%d %H:%M:%S'),
        "moved_to_spam" : now.strftime('%Y-%m-%d'),
        "delete_on"     : delete_on,
        "status"        : "pending_delete",
    }

    log['messages'].append(entry)
    _save_json(LOG_FILE, log)

    # Save a plain-text copy
    spam_file = Path(SPAM_FOLDER) / f"{msg_id}.txt"
    spam_file.write_text(
        f"ID      : {msg_id}\n"
        f"From    : {entry['sender']}\n"
        f"Subject : {entry['subject']}\n"
        f"Source  : {entry['source']}\n"
        f"Delete  : {delete_on}\n\n"
        f"{message.get('text', '')}"
    )

    print(f"[actions] 📁 Moved to spam folder  (ID={msg_id}, delete on {delete_on})")
    return msg_id

# ── handle spam (combined action) ────────────────────────────────────────────

def handle_spam(message: dict) -> dict:
    """Block sender + move to spam folder in one call."""
    sender = message.get('sender', 'unknown')
    block_sender(sender)
    msg_id = move_to_spam(message)
    return {"msg_id": msg_id, "sender_blocked": True}
