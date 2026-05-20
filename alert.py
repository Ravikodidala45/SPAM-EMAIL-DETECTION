import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# ── config (set via environment variables) ────────────────────────────────────
SMTP_HOST     = os.getenv('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT     = int(os.getenv('SMTP_PORT', 587))
SMTP_USER     = os.getenv('SMTP_USER', '')          # your Gmail address
SMTP_PASS     = os.getenv('SMTP_PASS', '')          # app password
ALERT_TO      = os.getenv('ALERT_TO', '')           # where to send alerts

# ── email alert ───────────────────────────────────────────────────────────────

def send_email_alert(spam_message: dict, msg_id: str = '') -> bool:
    """
    Send an email notification when spam is detected.
    Requires SMTP_USER, SMTP_PASS, ALERT_TO env vars.
    """
    if not all([SMTP_USER, SMTP_PASS, ALERT_TO]):
        print("[alert] ⚠️  Email alert skipped — SMTP env vars not set.")
        _log_alert(spam_message, msg_id, channel='email', sent=False)
        return False

    subject = f"🚨 Spam Detected [{msg_id}] — {spam_message.get('subject', 'No subject')}"
    body = (
        f"Spam was detected and moved to your spam folder.\n\n"
        f"ID      : {msg_id}\n"
        f"From    : {spam_message.get('sender', 'unknown')}\n"
        f"Source  : {spam_message.get('source', 'email')}\n"
        f"Time    : {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC\n"
        f"Subject : {spam_message.get('subject', '')}\n\n"
        f"Preview :\n{spam_message.get('text', '')[:300]}\n\n"
        f"This message will be auto-deleted in 30 days."
    )

    msg = MIMEMultipart()
    msg['From']    = SMTP_USER
    msg['To']      = ALERT_TO
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        print(f"[alert] 📧 Email alert sent to {ALERT_TO}")
        _log_alert(spam_message, msg_id, channel='email', sent=True)
        return True
    except Exception as e:
        print(f"[alert] ❌ Failed to send email alert: {e}")
        _log_alert(spam_message, msg_id, channel='email', sent=False)
        return False

# ── console alert (always works) ─────────────────────────────────────────────

def send_console_alert(spam_message: dict, msg_id: str = ''):
    """Print a formatted spam alert to stdout."""
    print("\n" + "═" * 55)
    print("  🚨  SPAM DETECTED")
    print("═" * 55)
    print(f"  ID      : {msg_id}")
    print(f"  From    : {spam_message.get('sender', 'unknown')}")
    print(f"  Source  : {spam_message.get('source', 'email')}")
    print(f"  Subject : {spam_message.get('subject', '')}")
    print(f"  Preview : {spam_message.get('text', '')[:80]}…")
    print(f"  Action  : Blocked + Moved to spam (auto-delete in 30 days)")
    print("═" * 55 + "\n")

# ── internal log ─────────────────────────────────────────────────────────────

def _log_alert(message: dict, msg_id: str, channel: str, sent: bool):
    import json, os
    log_path = 'data/alert_log.json'
    log = []
    if os.path.exists(log_path):
        with open(log_path) as f:
            log = json.load(f)
    log.append({
        "msg_id"  : msg_id,
        "sender"  : message.get('sender'),
        "channel" : channel,
        "sent"    : sent,
        "time"    : datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
    })
    os.makedirs('data', exist_ok=True)
    with open(log_path, 'w') as f:
        json.dump(log, f, indent=2)
