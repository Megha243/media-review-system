# User management, authentication
import datetime
import os
from media_review_system.db.models import User, Login, FavoriteMedia, Media
from media_review_system.db_sqlalchemy import session
from media_review_system.core.session import generate_token, save_session, get_valid_token_for_user, get_user_id_from_token

def _project_root_path():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def _terminal_session_file():
    session_id = os.environ.get("CLI_SESSION_ID")
    return os.path.join(_project_root_path(), f"current_session_{session_id}.txt")

def add_user(name, mailid, profile_pic=None, bio=None):
	user = User(name=name, mailid=mailid, profile_pic=profile_pic, bio=bio)
	session.add(user)
	session.commit()
	print(f"User '{name}' added successfully with ID {user.userid}.")

def list_users():
	users = session.query(User).all()
	if not users:
		print("No users found.")
	else:
		print("User List:")
		for user in users:
			print(f"ID: {user.userid} | Name: {user.name} | Email: {user.mailid} | Joined: {user.date_joined}")
	return

def get_user_by_mailid(mailid):
	user = session.query(User).filter_by(mailid=mailid).first()
	return user  # Returns a User object or None

def sign_up(name, mailid, password, profile_pic=None, bio=None):
	# Check if user exists
	existing_user = session.query(User).filter_by(mailid=mailid).first()
	if existing_user:
		return False
	# Add user
	user = User(
		name=name,
		mailid=mailid,
		date_joined=datetime.datetime.now(datetime.timezone.utc),
		profile_pic=profile_pic,
		bio=bio
	)
	session.add(user)
	session.commit()  # To get user.userid

	# Store password (plain for demo, use hash in production!)
	login = Login(
		userid=user.userid,
		emailid=mailid,
		password=password,
		last_login=None,
		failed_attempts=0,
		is_locked=0
	)
	session.add(login)
	session.commit()
	return True

def login(emailid, password):
	login_entry = session.query(Login).filter_by(emailid=emailid).first()
	if not login_entry:
		print("User not found.")
		return None
	elif login_entry.password != password:
		print("Password incorrect.")
		return None
	else:
		user = session.query(User).filter_by(userid=login_entry.userid).first()
		token = get_valid_token_for_user(user.userid)
		if not token:
			token = generate_token()
			save_session(user.userid, token)
		print(f"---Login successful!! Welcome, {user.name}!---")
		print(f"Your session token: {token}")
		return user  # Returns User object

def whoami():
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

def logout():
	import os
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

def add_favorite_media(user_id, media_id=None):
	"""
	Add favorite media for a user. If media_id is provided, use it (CLI mode). Otherwise, prompt interactively.
	"""
	if media_id is None:
		media_id = input("Enter Media ID to add to favorites: ").strip()
	# Check if media exists
	media = session.query(Media).filter_by(mediaId=int(media_id)).first()
	if not media:
		print("Media not found.")
		return
	# Check if already favorite
	existing = session.query(FavoriteMedia).filter_by(user_id=user_id, media_id=int(media_id)).first()
	if existing:
		print("Media already in favorites.")
		return
	fav = FavoriteMedia(user_id=user_id, media_id=int(media_id))
	session.add(fav)
	session.commit()
	print(f"Media '{media.name}' added to favorites.")

def list_favorite_media(user_id):
    favs = session.query(FavoriteMedia).filter_by(user_id=user_id).all()
    if not favs:
        print("No favorite media found.")
        return
    print("Your Favorite Media:")
    for fav in favs:
        media = session.query(Media).filter_by(mediaId=fav.media_id).first()
        print(f"{media.mediaId}: {media.type} - {media.name}")

def set_favorite_genre(user_id, genre=None):
	"""
	Set favorite genre for a user. If genre is provided, use it (CLI mode). Otherwise, prompt interactively.
	"""
	if genre is None:
		genre = input("Enter your favorite genre: ").strip()
	user = session.query(User).filter_by(userid=user_id).first()
	user.favorite_genre = genre
	session.commit()
	print(f"Favorite genre set to '{genre}'.")

