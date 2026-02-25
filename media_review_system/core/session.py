import json
import os
import secrets
from datetime import datetime, timezone

SESSION_FILE = os.path.join(os.path.dirname(__file__), '../../sessions.json')


def generate_token():
    return secrets.token_hex(32) #secrets is cryptographically secure, token_hex generates a random string of specified length (64 chars here) which is ideal for session tokens.
    #if random is used, it’s not secure and can be predicted. secrets ensures tokens are unique and hard to guess, enhancing security for user sessions.

def save_session(user_id, token):
    session_data = {}
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE, 'r') as f:
            try:
                session_data = json.load(f)
            except Exception:
                session_data = {}
    session_data[token] = {
        'user_id': user_id,
        'created_at': datetime.now(timezone.utc).isoformat()
    }
    with open(SESSION_FILE, 'w') as f:
        json.dump(session_data, f, indent=2) #Write back to file with indentation for readability. This file now tracks active sessions with associated user IDs and creation timestamps, allowing for token validation and expiry checks later on.


def get_user_id_from_token(token, max_age_hours=24):
    """
    Returns user_id if token is valid and not expired (default expiry: 24 hours), else None.
    """
    if not os.path.exists(SESSION_FILE):
        return None
    with open(SESSION_FILE, 'r') as f:
        try:
            session_data = json.load(f)
        except Exception:
            return None
    entry = session_data.get(token)
    if not entry:
        return None
    created_at = entry.get('created_at')
    if not created_at:
        return None
    try:
        created_dt = datetime.fromisoformat(created_at) #Because stored time is string.
        if created_dt.tzinfo is None:
            created_dt = created_dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None
    now = datetime.now(timezone.utc)
    age = (now - created_dt).total_seconds() / 3600.0
    if age > max_age_hours:
        return None
    return entry.get('user_id')

def get_valid_token_for_user(user_id, max_age_hours=24):
    """
    Returns a valid (unexpired) token for the user if it exists, else None.
    """
    if not os.path.exists(SESSION_FILE):
        return None
    with open(SESSION_FILE, 'r') as f:
        try:
            session_data = json.load(f)
        except Exception:
            return None
    now = datetime.now().astimezone()
    for token, entry in session_data.items():
        if str(entry.get('user_id')) == str(user_id):
            created_at = entry.get('created_at')
            if not created_at:
                continue
            try:
                created_dt = datetime.fromisoformat(created_at)
                if created_dt.tzinfo is None:
                    created_dt = created_dt.replace(tzinfo=now.tzinfo)
            except Exception:
                continue
            age = (now - created_dt).total_seconds() / 3600.0
            if age <= max_age_hours:
                return token
    return None

