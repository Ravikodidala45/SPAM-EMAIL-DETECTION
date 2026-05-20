import os, sys, json, argparse

sys.path.insert(0, os.path.dirname(__file__))

from src.predict import predict
from src.actions import handle_spam, is_blocked
from src.alert import send_console_alert
from src.scheduler import run_cleanup, get_pending_deletes

def process_message(message, send_email=False):
    text   = message.get('text', '')
    sender = message.get('sender', 'unknown')

    if is_blocked(sender):
        print(f"[app] Sender already blocked: {sender}")
        result = {'is_spam': True, 'label': 'spam', 'confidence': 1.0}
    else:
        result = predict(text)
        print(f"[app] Prediction: {result['label'].upper()} (confidence={result['confidence']})")

    if result['is_spam']:
        action = handle_spam(message)
        send_console_alert(message, action['msg_id'])
    else:
        print(f"[app] Not spam — no action taken.")

    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Spam Detection System')
    parser.add_argument('--train',   action='store_true')
    parser.add_argument('--check',   type=str)
    parser.add_argument('--cleanup', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--stats',   action='store_true')
    parser.add_argument('--sender',  type=str, default='test@example.com')
    parser.add_argument('--subject', type=str, default='')
    parser.add_argument('--source',  type=str, default='email')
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
    else:
        parser.print_help()