# Observer pattern implementation
class Observer:
    def __init__(self, user_id):
        self.user_id = user_id
    def notify(self, media_id, review):
        print("\n==============================")
        print(f"🔔 NOTIFICATION for User {self.user_id} 🔔")
        print(f"New review for your favorite media (ID {media_id})!")
        stars = "★" * int(review.rating) + "☆" * (5 - int(review.rating))
        print(f"  User {review.user_id} | Rating: {stars} ({review.rating}/5) | Comment: {review.comment}")
        print("==============================\n")

class NotificationManager:
    def __init__(self):
        self.observers = {}
    def register(self, media_id, user_id):
        if media_id not in self.observers:
            self.observers[media_id] = []
        self.observers[media_id].append(Observer(user_id))
    def notify_observers(self, media_id, review):
        if media_id in self.observers:
            for observer in self.observers[media_id]:
                observer.notify(media_id, review)

notification_manager = NotificationManager()

def register_favorite_observers():
    from media_review_system.db_sqlalchemy import session
    from media_review_system.db.models import FavoriteMedia
    favs = session.query(FavoriteMedia).all()
    for fav in favs:
        notification_manager.register(fav.media_id, fav.user_id)

from media_review_system.db.models import FavoriteMedia, Media, Review
from media_review_system.db_sqlalchemy import session
import os, json

# File to track read notifications per user
NOTIF_STATE_FILE = os.path.join(os.path.dirname(__file__), '../../notification_state.json')

def _load_notif_state():
    if os.path.exists(NOTIF_STATE_FILE):
        with open(NOTIF_STATE_FILE, 'r') as f:
            try:
                return json.load(f)
            except Exception:
                return {}
    return {}

def _save_notif_state(state):
    with open(NOTIF_STATE_FILE, 'w') as f:
        json.dump(state, f)

def get_notifications(user_id):
    # Find all favorite media for the current user
    favs = session.query(FavoriteMedia).filter_by(user_id=user_id).all()
    if not favs:
        print("You have no favorite media.")
        return

    notif_state = _load_notif_state()
    user_state = notif_state.get(str(user_id), {})
    new_found = False
    print("Notifications for your favorite media:")
    for fav in favs:
        media = session.query(Media).filter_by(mediaId=fav.media_id).first()
        print(f"\nMedia: {media.name} ({media.type})")
        # Get recent reviews for this media
        reviews = session.query(Review).filter_by(media_id=media.mediaId).order_by(Review.timestamp.desc()).limit(5).all()
        last_seen = user_state.get(str(media.mediaId), None)
        new_reviews = []
        for review in reviews:
            if last_seen is None or str(review.timestamp) > last_seen:
                new_reviews.append(review)
        if not new_reviews:
            print("  No new unread notifications available.")
        else:
            new_found = True
            for review in new_reviews:
                stars = "★" * int(review.rating) + "☆" * (5 - int(review.rating))
                print(f"  User {review.user_id} | Rating: {stars} ({review.rating}/5) | Comment: {review.comment}")
            # Mark the latest review as read
            if new_reviews:
                user_state[str(media.mediaId)] = str(new_reviews[0].timestamp)
    notif_state[str(user_id)] = user_state
    _save_notif_state(notif_state)
