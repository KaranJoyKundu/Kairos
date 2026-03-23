import hashlib
import json
import os
from datetime import datetime

ACTION_LOG = "C:\\Kairos\\action_log.json"

HARD_BLOCKED = [
    "payment", "bank", "transfer", "purchase", "crypto",
    "bkash", "nagad", "credit card", "wire", "send money"
]

REQUIRES_CONFIRMATION = [
    "send_email", "delete_files", "delete_emails",
    "send_message", "uninstall", "modify_system",
    "post_social", "format"
]

SAFE_AUTONOMOUS = [
    "read_email", "read_messages", "screenshot",
    "open_app", "close_app", "play_music",
    "dark_mode", "block_games", "set_reminder"
]

def generate_action_id(action, payload):
    content = f"{action}{json.dumps(payload)}{datetime.now().strftime('%Y%m%d%H%M')}"
    return hashlib.md5(content.encode()).hexdigest()[:8]

def load_action_log():
    if os.path.exists(ACTION_LOG):
        with open(ACTION_LOG, "r") as f:
            return json.load(f)
    return {"executed": []}

def is_duplicate(action_id):
    log = load_action_log()
    return action_id in log["executed"]

def log_action(action_id, action, payload):
    log = load_action_log()
    log["executed"].append(action_id)
    log["executed"] = log["executed"][-100:]
    with open(ACTION_LOG, "w") as f:
        json.dump(log, f, indent=2)

def safety_check(action, payload={}, user_text=""):
    # Check hard blocked keywords in user text
    user_lower = user_text.lower()
    for blocked in HARD_BLOCKED:
        if blocked in user_lower:
            return {
                "allowed": False,
                "reason": f"HARD BLOCKED: This involves '{blocked}'. Kairos never handles payments or financial transactions.",
                "type": "hard_block"
            }

    # Check if action requires confirmation
    if action in REQUIRES_CONFIRMATION:
        action_id = generate_action_id(action, payload)

        if is_duplicate(action_id):
            return {
                "allowed": False,
                "reason": "Duplicate action detected. Already executed recently.",
                "type": "duplicate"
            }

        return {
            "allowed": False,
            "reason": f"CONFIRMATION REQUIRED for: {action}",
            "preview": payload,
            "action_id": action_id,
            "type": "needs_confirmation"
        }

    return {"allowed": True, "type": "safe"}

def confirm_action(action_id, action, payload):
    log_action(action_id, action, payload)
    return {"allowed": True, "type": "confirmed"}