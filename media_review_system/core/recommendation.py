from media_review_system.db.models import Media, Review
from media_review_system.db_sqlalchemy import session
from sqlalchemy import func
from media_review_system.cache import cache_get, cache_set

def top_rated():
    cache_key = "top_rated_media"
    results = cache_get(cache_key)
    if results is not None:
        print("Displaying top rated media using cached memory:")
    else:
        results = (
            session.query(
                Media.mediaId,
                Media.name,
                Media.type,
                func.avg(Review.rating).label('avg_rating')
            )
            .join(Review, Media.mediaId == Review.media_id)
            .group_by(Media.mediaId)
            .having(func.count(Review.review_id) > 0)
            .order_by(func.avg(Review.rating).desc())
            .limit(10)
            .all()
        )
        cache_set(cache_key, results)
    if not results:
        print("No rated media found.")
    else:
        print("Top Rated Media:")
        for mediaId, name, media_type, avg_rating in results:
            stars = "★" * int(round(avg_rating)) + "☆" * (5 - int(round(avg_rating)))
            print(f"{mediaId}: {media_type} - {name} | Average Rating: {stars} ({avg_rating:.2f}/5)")

def recommend(user_id):
    # Step 1: Get media reviewed by current user
    user_media = set(
        r.media_id for r in session.query(Review.media_id).filter_by(user_id=user_id).all()
    )
    if not user_media:
        print("No recommendations yet. Rate some media first!")
        return

    # Step 2: Find other users who reviewed the same media
    other_users = set(
        r.user_id for r in session.query(Review.user_id)
        .filter(Review.media_id.in_(user_media), Review.user_id != user_id)
        .all()
    )

    # Step 3: For each other user, count overlap
    similarity = {}
    for other in other_users:
        other_media = set(
            r.media_id for r in session.query(Review.media_id).filter_by(user_id=other).all()
        )
        overlap = len(user_media & other_media)
        similarity[other] = overlap #measuring similarity by count of common media reviewed, can also use cosine similarity or other metrics based on ratings/comments for more accuracy

    # Step 4: Pick most similar user(s)
    if not similarity:
        print("No similar users found.")
        return
    most_similar = max(similarity, key=similarity.get)

    # Step 5: Recommend media rated highly by similar user, not yet reviewed by current user
    recommended_media = set(
        r.media_id for r in session.query(Review.media_id)
        .filter_by(user_id=most_similar)
        .filter(Review.rating >= 4)
        .all()
    ) - user_media

    if not recommended_media:
        print("No new recommendations found from similar users.")
    else:
        rec_media = session.query(Media).filter(Media.mediaId.in_(recommended_media)).all()
        print("Collaborative Recommendations for You:")
        for media in rec_media:
            print(f"{media.mediaId}: {media.type} - {media.name}")
