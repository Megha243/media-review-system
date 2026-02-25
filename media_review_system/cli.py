import os
import argparse


def main():
    parser = argparse.ArgumentParser(description="Media Review System CLI")
    parser.add_argument('--list', action='store_true', help='View all media')
    parser.add_argument('--add-media', nargs=10, metavar=('TYPE', 'NAME', 'RELEASE_YEAR', 'GENRE', 'ACTORS', 'DIRECTOR', 'LANGUAGE', 'DURATION', 'DESCRIPTION', 'POSTER_URL'), help='Add new media (no login required)')
    parser.add_argument('--search', metavar='TITLE', help='Search media by title')
    parser.add_argument('--review', nargs=4, metavar=('MEDIA_ID', 'USER_ID', 'RATING', 'COMMENT'), help='Add a review (requires --token). Usage: --review MEDIA_ID USER_ID RATING COMMENT --token SESSION_TOKEN')
    parser.add_argument('--concurrent-bulk-review', nargs=2, metavar=('FILE_NAME', 'USER_ID'), help='Add multiple reviews concurrently from file (requires --token). Usage: --concurrent-bulk-review FILE USER_ID --token SESSION_TOKEN')
    parser.add_argument('--top-rated', action='store_true', help='Get top-rated media')
    parser.add_argument('--show-reviews', metavar='MEDIA_ID', help='Display all reviews for a specific media')
    parser.add_argument('--recommend', metavar='USER_ID', help='Get recommendations for a user (requires --token). Usage: --recommend USER_ID --token SESSION_TOKEN')
    parser.add_argument('--notification', metavar='USER_ID', help='Get notifications for a user (requires --token). Usage: --notification USER_ID --token SESSION_TOKEN')
    
    parser.add_argument('--sign-up', nargs=5, metavar=('NAME', 'MAILID', 'PASSWORD', 'PROFILE_PIC', 'BIO'), help='Register new user with password')
    parser.add_argument('--list-users', action='store_true', help='List all users')
    parser.add_argument('--login', nargs=2, metavar=('EMAILID', 'PASSWORD'), help='User login')
    parser.add_argument('--whoami', action='store_true', help='Show info for currently logged-in user in this terminal')
   
    parser.add_argument('--add-favorite', nargs=2, metavar=('USER_ID', 'MEDIA_ID'), help='Add favorite media for user (requires --token). Usage: --add-favorite USER_ID MEDIA_ID --token SESSION_TOKEN')
    parser.add_argument('--list-favorite', metavar='USER_ID', help='List favorite media for user (requires --token). Usage: --list-favorite USER_ID --token SESSION_TOKEN')
    parser.add_argument('--set-favorite-genre', nargs=2, metavar=('USER_ID', 'GENRE'), help='Set favorite genre for user (requires --token). Usage: --set-favorite-genre USER_ID GENRE --token SESSION_TOKEN')
    parser.add_argument('--token', metavar='SESSION_TOKEN', help='Session token for protected actions')
    parser.add_argument('--logout', action='store_true', help='Logout current terminal session')
    args = parser.parse_args()

    if args.list_users:
        from media_review_system.core.user import list_users
        list_users()
        
    elif args.login:
        from media_review_system.core.user import login, _terminal_session_file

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
            from media_review_system.core.session import get_user_id_from_token, get_valid_token_for_user

            token = get_valid_token_for_user(user.userid)
            if token and current_session_file:
                with open(current_session_file, 'w') as cf:
                    cf.write(token)

            print(f"User ID: {user.userid}")
            print(f"Terminal Session ID: {session_id}")
        else:
            print("Login failed. Invalid credentials.")

    elif args.sign_up:
        from media_review_system.core.user import sign_up

        name, mailid, password, profile_pic, bio = args.sign_up
        result = sign_up(name, mailid, password, profile_pic, bio)
        if result:
            print("User registered successfully. You can now login.")
        else:
            print("Registration failed. Email may already be in use.")

    elif args.search: #search_media
        from media_review_system.core.media import  search_media

        search_media(args.search)

    elif args.list:#list all media
        from media_review_system.core.media import list_media

        list_media()

    elif args.add_media:
        from media_review_system.core.media import add_media

        add_media(*args.add_media)

    elif args.show_reviews:
        from media_review_system.core.review import display_reviews_for_media

        display_reviews_for_media(args.show_reviews)

    elif args.top_rated:
        from media_review_system.core.recommendation import top_rated

        top_rated()

    elif args.recommend:
        from media_review_system.core.session import get_user_id_from_token
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.recommend):
            print("[ERROR] Valid session token required for this action.")
            return
        from media_review_system.core.recommendation import top_rated, recommend
        recommend(args.recommend)

    elif args.notification:
        from media_review_system.core.session import get_user_id_from_token
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.notification):
            print("[ERROR] Valid session token required for this action.")
            return
        from media_review_system.core.notification import get_notifications

        get_notifications(args.notification)


    elif args.whoami:
        from media_review_system.core.user import whoami

        whoami()

    elif args.add_favorite:
        from media_review_system.core.session import get_user_id_from_token
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.add_favorite[0]):
            print("[ERROR] Valid session token required for this action.")
            return
        user_id, media_id = args.add_favorite
        from media_review_system.core.user import add_favorite_media

        add_favorite_media(user_id, media_id)

    elif args.list_favorite:
        from media_review_system.core.session import get_user_id_from_token
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.list_favorite):
            print("[ERROR] Valid session token required for this action.")
            return
        from media_review_system.core.user import list_favorite_media

        list_favorite_media(args.list_favorite)

    elif args.review:
        from media_review_system.core.session import get_user_id_from_token
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.review[1]):
            print("[ERROR] Valid session token required for this action.")
            return
        media_id, user_id, rating, comment = args.review
        from media_review_system.core.review import add_review

        add_review(media_id, user_id, rating, comment)

    elif args.set_favorite_genre:
        from media_review_system.core.session import get_user_id_from_token
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.set_favorite_genre[0]):
            print("[ERROR] Valid session token required for this action.")
            return
        user_id, genre = args.set_favorite_genre
        from media_review_system.core.user import set_favorite_genre

        set_favorite_genre(user_id, genre)

    elif args.concurrent_bulk_review: #first we are authenticating the user by validating the session token, then we are calling the bulk_review function with the provided file name and user ID. This ensures that only authenticated users can perform bulk review operations, and it maintains the security of the system while allowing for efficient review management.
        token_user_id = get_user_id_from_token(args.token) if args.token else None
        if not args.token or str(token_user_id) != str(args.concurrent_bulk_review[1]):
            print("[ERROR] Valid session token required for this action.")
            return
        file_name, user_id = args.concurrent_bulk_review
        from media_review_system.core.review import  bulk_review
        bulk_review(file_name, user_id)
    
    elif args.logout:
        from media_review_system.core.user import logout
        logout() ## python -m media_review_system.cli --logout

    else:
        parser.print_help()
if __name__ == "__main__":
    main()
