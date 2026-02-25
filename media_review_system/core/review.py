from media_review_system.cache import cache_get, cache_set
from media_review_system.db.models import Review, Media, FavoriteMedia
from media_review_system.db_sqlalchemy import Session, session
import threading

# Global lock for thread safety in add_review
_review_lock = threading.Lock()

def add_review(media_id, user_id, rating=None, comment=None):
    """
    Add a review. If rating and comment are provided, use them (CLI mode). Otherwise, prompt interactively.
    """
    if rating is None or comment is None:
        while True:
            try:
                rating = int(input("Enter rating (1-5): "))
                if 1 <= rating <= 5:
                    break
                else:
                    print("Rating must be between 1 and 5.")
            except ValueError:
                print("Please enter a valid integer between 1 and 5.")
        comment = input("Enter your review: ")
    else:
        rating = int(rating)
    with _review_lock:
        thread_session = Session()
        try:
            existing_review = thread_session.query(Review).filter_by(user_id=user_id, media_id=media_id).first()
            if existing_review:
                print("You have already reviewed this media.")
                return
            review = Review(user_id=user_id, media_id=media_id, rating=rating, comment=comment)
            thread_session.add(review)
            thread_session.commit()
            # Observer pattern: notify favorite users
            try:
                from media_review_system.core.notification import notification_manager, register_favorite_observers
                register_favorite_observers()
                notification_manager.notify_observers(media_id, review)
            except Exception as e:
                print(f"[Observer] Notification error: {e}")
            print("Review added successfully.")
        finally:
            thread_session.close()

def display_reviews_for_media(media_id):
    media = session.query(Media).filter_by(mediaId=media_id).first()
    if not media:
        print(f"No media found with ID {media_id}.")
        return
    print(f"Reviews for Media ID {media_id}: '{media.name}' ({media.type})\n" + "-"*50)
    cache_key = f"reviews:{media_id}"
    reviews = cache_get(cache_key)
    if reviews is None:
        reviews = session.query(Review).filter_by(media_id=media_id).all()
        cache_set(cache_key, reviews, expire=300)
    if not reviews:
        print("No reviews yet for this media.")
    else:
        for review in reviews:
            stars = "★ " * int(review.rating) + "☆ " * (5 - int(review.rating))
            print(f"User {review.user_id} | Rating: {stars} ({review.rating}/5)\nReview: {review.comment}\n")

def bulk_review(file_name, user_id):
    try:
        with open(file_name, 'r') as f: #'with' keyword ensures file is properly closed automatically after processing, even if exceptions occur. It’s a best practice for file handling.
            threads = [] #stores all thread objects created for adding reviews concurrently. After starting all threads, we call join() on each to wait for their completion before proceeding.
            for line in f:
                parts = line.strip().split(',')
                if len(parts) >= 3:
                    media_id, rating, comment = parts[0], parts[1], ','.join(parts[2:])
                    t = threading.Thread(target=add_review, args=(media_id, user_id, rating, comment))
                    threads.append(t)
                    t.start()
            for t in threads:
                t.join() #"Wait until this thread finishes."If you don’t use join:Program may exit before threads complete.
        print("Concurrent bulk reviews added successfully.")
    except FileNotFoundError:
        print("File not found.")
    return
from concurrent.futures import ThreadPoolExecutor

def bulk_review_ThreadPool(file_name, user_id):
    try:
        with open(file_name, 'r') as f:# "With" When it exits:It automatically waits for all tasksIt automatically joins threads. It automatically shuts down pool
            with ThreadPoolExecutor(max_workers=5) as executor: #Only 5 threads will run at the same time...If 100 tasks exist, they will run in batches of 5
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) >= 3:
                        media_id = parts[0]
                        rating = parts[1]
                        comment = ','.join(parts[2:])

                        executor.submit( # "Schedule this function to run in thread pool."You don’t manually create or start threads anymore. Executor handles everything.
                            add_review,
                            media_id,
                            user_id,
                            rating,
                            comment
                        )

        print("Concurrent bulk reviews added successfully.")

    except FileNotFoundError:
        print("File not found.")

