import pytest
from media_review_system.core.user import sign_up, login
from media_review_system.core.media import add_media, get_media_by_id
from media_review_system.core.review import add_review
from media_review_system.db_sqlalchemy import session, engine
from media_review_system.db.models import Base
from media_review_system.db.models import User, Media, Review
import os
import tempfile
import threading
from unittest import mock
from media_review_system.core.review import bulk_review, display_reviews_for_media
from media_review_system.core.notification import notification_manager, register_favorite_observers
from media_review_system.db.models import FavoriteMedia

# Before running tests:  Drop all tables, Recreate schema, Clean slate. That ensures: Tests are isolated and deterministic
def setup_module(module):
    # Clean up test users/media/reviews before each module
    session.rollback()
    # Drop and recreate all tables for a clean slate
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session.commit()

def teardown_module(module):
    # Clean up after tests
    session.rollback()
    # Drop and recreate all tables to clean up
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    session.commit()
# A. Authentication Testing
def test_user_registration_and_login():
    # Register
    result = sign_up('TestUser', 'testuser@test.com', 'testpass', '', '')
    assert result is True
    # Login
    user = login('testuser@test.com', 'testpass')
    assert user is not None
    assert user.mailid == 'testuser@test.com'

# B. Factory Pattern Testing
def test_media_factory_and_creation():
    add_media('Movie', 'Test Movie', 2026, 'Action', 'Actor1,Actor2', 'Director1', 'English', 120, 'A test movie', 'http://example.com/poster.jpg')
    media = get_media_by_id(1)
    assert media is not None
    assert media.type == 'Movie'
    assert media.name == 'Test Movie'

# C. Duplicate Review Prevention
def test_add_review_and_duplicate_prevention():
    # Add review
    add_review(1, 1, 5, 'Great!')
    # Try to add duplicate review
    import io, sys
    captured = io.StringIO()
    sys.stdout = captured
    add_review(1, 1, 4, 'Duplicate!')
    sys.stdout = sys.__stdout__
    assert 'already reviewed this media' in captured.getvalue()

# D. Bulk Review Testing (File Handling)
#Create temporary file, Write valid & invalid reviews, Run bulk_review(), Verify only valid inserted.
# You are testing: File parsing, Validation logic, DB constraints
def test_bulk_review_adds_multiple_reviews():
    # Prepare a temp file with valid and invalid reviews
    fd, path = tempfile.mkstemp(text=True)
    try:
        with os.fdopen(fd, 'w') as f:
            f.write('1,5,Excellent!\n')
            f.write('1,6,InvalidRating\n')  # Invalid rating
            f.write('1,4,Pretty good\n')
        # Add a user and media for the reviews
        sign_up('BulkUser', 'bulkuser@test.com', 'bulkpass', '', '')
        add_media('Movie', 'Bulk Movie', 2026, 'Action', 'Actor1', 'Director1', 'English', 120, 'Bulk test', 'http://example.com/poster.jpg')
        bulk_review(path, 1)
        reviews = session.query(Review).filter_by(user_id=1, media_id=1).all()
        assert len(reviews) == 1  # Only one review allowed per user/media
    finally:
        os.remove(path)
# E. Cache Testing with Mocking
def test_display_reviews_for_media_uses_cache():
    # Add a review and ensure cache is used
    sign_up('CacheUser', 'cacheuser@test.com', 'cachepass', '', '')
    add_media('Movie', 'Cache Movie', 2026, 'Action', 'Actor1', 'Director1', 'English', 120, 'Cache test', 'http://example.com/poster.jpg')
    add_review(1, 1, 5, 'Cached!')
    # Patch cache_get to simulate cache hit
    with mock.patch('media_review_system.core.review.cache_get', return_value=[Review(user_id=1, media_id=1, rating=5, comment='Cached!')]):
        captured = mock.Mock()
        with mock.patch('builtins.print', captured):
            display_reviews_for_media(1)
        # Should print the review from cache
        assert any('Cached!' in str(call) for call in captured.call_args_list)

# F. Observer Pattern Testing: You’re testing:Observer registration, Notification trigger, Integration with review logic,  even mock observer.notify.
def test_observer_notification_on_favorite_review():
    # Add two users, media, favorite, and review
    sign_up('ObsUser', 'obsuser@test.com', 'obspass', '', '')
    sign_up('ObsFan', 'obsfan@test.com', 'fanpass', '', '')
    add_media('Movie', 'Obs Movie 2', 2027, 'Action', 'Actor1', 'Director1', 'English', 120, 'Obs test 2', 'http://example.com/poster2.jpg')
    fav = FavoriteMedia(user_id=2, media_id=2)  # user 2 is the fan of media 2
    session.add(fav)
    session.commit()
    register_favorite_observers()
    # Print observer list for debugging
    observer_list = notification_manager.observers.get(2, [])
    print('Observer list:', [(obs.user_id, id(obs)) for obs in observer_list])
    # Patch all observers for user 2
    patched = []
    for obs in observer_list:
        if getattr(obs, 'user_id', None) == 2:
            p = mock.patch.object(obs, 'notify', autospec=True)
            patched.append(p)
    # Start all patches
    mocks = [p.start() for p in patched]
    try:
        add_review(2, 1, 5, 'Observer!')  # user 1 reviews media 2, user 2 is notified
        # At least one observer for user 2 should have been called
        assert any(m.called for m in mocks), 'No observer for user 2 was notified.'
    finally:
        for p in patched:
            p.stop()

# You:Spawn 5 threads, All attempt same review, Assert only 1 review inserted
# This tests:Thread safety, Duplicate prevention logic,Race condition handling
def test_concurrent_bulk_review_thread_safety():
    # Add user and media
    sign_up('ThreadUser', 'threaduser@test.com', 'threadpass', '', '')
    add_media('Movie', 'Thread Movie', 2026, 'Action', 'Actor1', 'Director1', 'English', 120, 'Thread test', 'http://example.com/poster.jpg')
    def review_task():
        add_review(1, 1, 5, 'Threaded!')
    threads = [threading.Thread(target=review_task) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    # Only one review should exist due to duplicate prevention
    reviews = session.query(Review).filter_by(user_id=1, media_id=1).all()
    assert len(reviews) == 1