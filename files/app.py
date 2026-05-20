"""
app.py — SPAM DETECTION SYSTEM
===============================
Full pipeline: detect → block sender → move to spam → alert → auto-delete in 30 days

Usage:
  python app.py --train                  # train the model first
  python app.py --check "message text"   # classify a single message
  python app.py --cleanup                # run 30-day auto-delete
  python app.py --cleanup --dry-run      # preview what would be deleted
  python app.py --stats                  # show spam stats
"""

import argparse
import json
import os
from src.predict   import predict
from src.actions   import handle_spam, is_blocked
from src.alert     import send_console_alert, send_email_alert
from src.scheduler import run_cleanup, get_pending_deletes

# ── full pipeline ─────────────────────────────────────────────────────────────

def process_message(message: dict, send_email: bool = False):
    """
    Run a message through the full spam detection pipeline.

    message = {
        'sender' : 'spammer@fake.com',
        'subject': 'You won!',
        'text'   : 'Click here to claim your prize...',
        'source' : 'email'   # email | sms | social
    }
    """
    text   = message.get('text', '')
    sender = message.get('sender', 'unknown')

    # 1️⃣  Check if sender is already blocked
    if is_blocked(sender):
        print(f"[app] 🚫 Sender already blocked: {sender} — skipping to spam.")
        result = {'is_spam': True, 'label': 'spam', 'confidence': 1.0}
    else:
        # 2️⃣  ML classification
        result = predict(text)
        print(f"[app] Prediction: {result['label'].upper()}  "
              f"(confidence={result['confidence']})")

    if result['is_spam']:
        # 3️⃣  Block + move to spam folder
        action = handle_spam(message)
        msg_id = action['msg_id']

        # 4️⃣  Send alerts
        send_console_alert(message, msg_id)
        if send_email:
            send_email_alert(message, msg_id)
    else:
        print(f"[app] ✅ Not spam — no action taken.")

    return result

# ── stats ─────────────────────────────────────────────────────────────────────

def show_stats():
    log_path     = 'data/spam_log.json'
    blocked_path = 'data/blocked_senders.json'
    del_path     = 'data/delete_log.json'

    spam_log = json.load(open(log_path))     if os.path.exists(log_path)     else {"messages": []}
    blocked  = json.load(open(blocked_path)) if os.path.exists(blocked_path) else {"blocked": []}
    del_log  = json.load(open(del_path))     if os.path.exists(del_path)     else {"deleted": []}

    pending = get_pending_deletes()

    print("\n" + "═" * 45)
    print("  📊  SPAM DETECTION — STATS")
    print("═" * 45)
    print(f"  Total spam caught   : {len(spam_log['messages']) + len(del_log['deleted'])}")
    print(f"  Pending (in folder) : {len(spam_log['messages'])}")
    print(f"  Auto-deleted        : {len(del_log['deleted'])}")
    print(f"  Blocked senders     : {len(blocked['blocked'])}")
    print(f"  Awaiting deletion   : {len(pending)}")
    print("═" * 45 + "\n")

# ── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Spam Detection System')
    parser.add_argument('--train',   action='store_true', help='Train the ML model')
    parser.add_argument('--check',   type=str,            help='Classify a message')
    parser.add_argument('--cleanup', action='store_true', help='Run 30-day auto-delete')
    parser.add_argument('--dry-run', action='store_true', help='Preview cleanup without deleting')
    parser.add_argument('--stats',   action='store_true', help='Show spam statistics')
    parser.add_argument('--sender',  type=str, default='test@example.com')
    parser.add_argument('--subject', type=str, default='')
    parser.add_argument('--source',  type=str, default='email', choices=['email','sms','social'])
    args = parser.parse_args()

    if args.train:
        from src.train import train
        train()

    elif args.check:
        process_message({
            'sender' : args.sender,
            'subject': args.subject,
            'text'   : args.check,
            'source' : args.source,
        })

    elif args.cleanup:
        run_cleanup(dry_run=args.dry_run)

    elif args.stats:
        show_stats()

    else:
        parser.print_help()
