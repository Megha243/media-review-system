import threading
import os, json
import argparse
import getpass
from media_review_system.db.models import User, Media, Review
from media_review_system.db_sqlalchemy import session
from media_review_system.core.user import add_user, get_user_by_mailid, sign_up, login, add_favorite_media, list_favorite_media, set_favorite_genre
from media_review_system.core.media import add_media, get_media_by_id, list_media, search_media
from media_review_system.core.review import add_review, display_reviews_for_media, bulk_review
from media_review_system.core.notification import get_notifications
from media_review_system.core.recommendation import top_rated, recommend
from media_review_system.core.session import get_user_id_from_token, get_valid_token_for_user


def _project_root_path():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


import os

# def _terminal_session_file():
#     session_id = os.environ.get("CLI_SESSION_ID")

#     if not session_id:
#         print("No terminal session ID found. Please login first.")
#         return None

#     return os.path.join(
#         _project_root_path(),
#         f"current_session_{session_id}.txt"
#     )
import os
import uuid
import tempfile

# def _terminal_session_file():
#     terminal_id = os.environ.get("WT_SESSION")  # Windows Terminal unique ID

#     if not terminal_id:
#         terminal_id = os.getpid()  # fallback

#     temp_dir = tempfile.gettempdir()

#     return os.path.join(temp_dir, f"media_cli_session_{terminal_id}.txt")

def _terminal_session_file():
    session_id = os.environ.get("CLI_SESSION_ID")
    return os.path.join(_project_root_path(), f"current_session_{session_id}.txt")


def _legacy_process_session_file():
    return os.path.join(_project_root_path(), f"current_session_{os.getpid()}.txt")


def _legacy_global_session_file():
    return os.path.join(_project_root_path(), 'current_session_token.txt')

def main():
    parser = argparse.ArgumentParser(description="Media Review System CLI")
    parser.add_argument('--list', action='store_true', help='View all media')
    parser.add_argument('--add-media', nargs=10, metavar=('TYPE', 'NAME', 'RELEASE_YEAR', 'GENRE', 'ACTORS', 'DIRECTOR', 'LANGUAGE', 'DURATION', 'DESCRIPTION', 'POSTER_URL'), help='Add new media (no login required)')
    parser.add_argument('--review', nargs=4, metavar=('MEDIA_ID', 'USER_ID', 'RATING', 'COMMENT'), help='Add a review (requires --token). Usage: --review MEDIA_ID USER_ID RATING COMMENT --token SESSION_TOKEN')
    parser.add_argument('--bulk-review', nargs=2, metavar=('FILE_NAME', 'USER_ID'), help='Add multiple reviews from file (requires --token). Usage: --bulk-review FILE USER_ID --token SESSION_TOKEN')
    parser.add_argument('--concurrent-bulk-review', nargs=2, metavar=('FILE_NAME', 'USER_ID'), help='Add multiple reviews concurrently from file (requires --token). Usage: --concurrent-bulk-review FILE USER_ID --token SESSION_TOKEN')
        # ...existing code...
    parser.add_argument('--search', metavar='TITLE', help='Search media by title')
    parser.add_argument('--top-rated', action='store_true', help='Get top-rated media')
    parser.add_argument('--recommend', metavar='USER_ID', help='Get recommendations for a user (requires --token). Usage: --recommend USER_ID --token SESSION_TOKEN')
    parser.add_argument('--notification', metavar='USER_ID', help='Get notifications for a user (requires --token). Usage: --notification USER_ID --token SESSION_TOKEN')
    parser.add_argument('--add-user', nargs=4, metavar=('NAME', 'MAILID', 'PROFILE_PIC', 'BIO'), help='Add a new user (no password, not for login)')
    parser.add_argument('--sign-up', nargs=5, metavar=('NAME', 'MAILID', 'PASSWORD', 'PROFILE_PIC', 'BIO'), help='Register new user with password')
    parser.add_argument('--list-users', action='store_true', help='List all users')
    parser.add_argument('--login', nargs=2, metavar=('EMAILID', 'PASSWORD'), help='User login')
    parser.add_argument('--show-reviews', metavar='MEDIA_ID', help='Display all reviews for a specific media')
    parser.add_argument('--whoami', action='store_true', help='Show info for currently logged-in user in this terminal')
    parser.add_argument('--add-favorite', nargs=2, metavar=('USER_ID', 'MEDIA_ID'), help='Add favorite media for user (requires --token). Usage: --add-favorite USER_ID MEDIA_ID --token SESSION_TOKEN')
    parser.add_argument('--list-favorite', metavar='USER_ID', help='List favorite media for user (requires --token). Usage: --list-favorite USER_ID --token SESSION_TOKEN')
    parser.add_argument('--set-favorite-genre', nargs=2, metavar=('USER_ID', 'GENRE'), help='Set favorite genre for user (requires --token). Usage: --set-favorite-genre USER_ID GENRE --token SESSION_TOKEN')
    parser.add_argument('--token', metavar='SESSION_TOKEN', help='Session token for protected actions')
    parser.add_argument('--logout', action='store_true', help='Logout current terminal session')
    args = parser.parse_args()

    if args.list_users:
        from media_review_system.db.models import User
        users = session.query(User).all()
        if not users:
            print("No users found.")
        else:
            print("User List:")
            for user in users:
                print(f"ID: {user.userid} | Name: {user.name} | Email: {user.mailid} | Joined: {user.date_joined}")
        return
    # elif args.login:

    #     emailid, password = args.login
    #     user = login(emailid, password)
    #     current_session_file = _terminal_session_file()
    #     project_root = _project_root_path()

    #     with open(os.path.join(project_root, 'last_login_email.txt'), 'w') as f:
    #         f.write(emailid)

    #     if user:
    #         token = get_valid_token_for_user(user.userid)
    #         if token:
    #             with open(current_session_file, 'w') as cf:
    #                 cf.write(token)
    #         print(f"User ID: {user.userid}")
    #     else:
    #         if os.path.exists(current_session_file):
    #             os.remove(current_session_file)
    #         print("Login failed. Invalid credentials.")

    elif args.login:

        emailid, password = args.login
        user = login(emailid, password)

        if user:
            import uuid

            # Generate terminal-specific session ID if not already set
            session_id = os.environ.get("CLI_SESSION_ID")
            if not session_id:
                session_id = str(uuid.uuid4())
                os.environ["CLI_SESSION_ID"] = session_id

            current_session_file = _terminal_session_file()

            token = get_valid_token_for_user(user.userid)
            if token and current_session_file:
                with open(current_session_file, 'w') as cf:
                    cf.write(token)

            print(f"--- Login successful!! Welcome, {user.name}! ---")
            print(f"User ID: {user.userid}")
            print(f"Terminal Session ID: {session_id}")
        else:
            print("Login failed. Invalid credentials.")

    elif args.search:
        search_media(args.search)
    elif args.top_rated:
        top_rated()
    elif args.recommend:
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.recommend):
            print("[ERROR] Valid session token required for this action.")
            return
        recommend(args.recommend)
    elif args.notification:
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.notification):
            print("[ERROR] Valid session token required for this action.")
            return
        get_notifications(args.notification)


    # elif args.whoami:
    #     current_session_file = _terminal_session_file()
    #     if not os.path.exists(current_session_file):
    #         legacy_file = _legacy_process_session_file()
    #         if os.path.exists(legacy_file):
    #             current_session_file = legacy_file
    #         else:
    #             legacy_global_file = _legacy_global_session_file()
    #             if os.path.exists(legacy_global_file):
    #                 current_session_file = legacy_global_file
    #             else:
    #                 print("No user is currently logged in.")
    #                 return

        # if not os.path.exists(current_session_file):
        #     print("No user is currently logged in.")
        #     return

        # with open(current_session_file, 'r') as cf:
        #     token = cf.read().strip()

        # user_id = get_user_id_from_token(token) if token else None
        # if not user_id:
        #     print("No user is currently logged in.")
        #     return

        # from media_review_system.db.models import User
        # user = session.query(User).filter_by(userid=user_id).first()
        # if user:
        #     print(f"User ID: {user.userid} | Name: {user.name} | Email: {user.mailid} | Session Token: {token}")
        # else:
        #     print("User not found.")
    elif args.whoami:

        current_session_file = _terminal_session_file()

        if not current_session_file or not os.path.exists(current_session_file):
            print("No user is currently logged in for this terminal.")
            return

        with open(current_session_file, 'r') as cf:
            token = cf.read().strip()

        user_id = get_user_id_from_token(token) if token else None

        if not user_id:
            print("No user is currently logged in.")
            return

        from media_review_system.db.models import User
        user = session.query(User).filter_by(userid=user_id).first()

        if user:
            print(f"User ID: {user.userid} | Name: {user.name} | Email: {user.mailid}")
        else:
            print("User not found.")

    elif args.add_favorite:
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.add_favorite[0]):
            print("[ERROR] Valid session token required for this action.")
            return
        user_id, media_id = args.add_favorite
        add_favorite_media(user_id, media_id)
    elif args.list_favorite:
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.list_favorite):
            print("[ERROR] Valid session token required for this action.")
            return
        list_favorite_media(args.list_favorite)
    elif args.set_favorite_genre:
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.set_favorite_genre[0]):
            print("[ERROR] Valid session token required for this action.")
            return
        user_id, genre = args.set_favorite_genre
        set_favorite_genre(user_id, genre)
    elif args.concurrent_bulk_review:
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.concurrent_bulk_review[1]):
            print("[ERROR] Valid session token required for this action.")
            return
        file_name, user_id = args.concurrent_bulk_review
        try:
            with open(file_name, 'r') as f:
                threads = []
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) >= 3:
                        media_id, rating, comment = parts[0], parts[1], ','.join(parts[2:])
                        t = threading.Thread(target=add_review, args=(media_id, user_id, rating, comment))
                        threads.append(t)
                        t.start()
                for t in threads:
                    t.join()
            print("Concurrent bulk reviews added successfully.")
        except FileNotFoundError:
            print("File not found.")
        return
        # ...existing code...
    elif args.logout:

        current_session_file = _terminal_session_file()

        if not current_session_file:
            print("No terminal session ID found.")
            return

        if not os.path.exists(current_session_file):
            print("No user is currently logged in for this terminal.")
            return

        # Optional: read token before deleting (if you want to invalidate in DB)
        with open(current_session_file, 'r') as cf:
            token = cf.read().strip()

        # Remove terminal session file
        os.remove(current_session_file)

        print("Logout successful for this terminal.")

    else:
        parser.print_help()
# python -m media_review_system.cli --logout
if __name__ == "__main__":
    main()
