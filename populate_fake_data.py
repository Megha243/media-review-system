from faker import Faker
from media_review_system.db.models import User, Media, Review
from media_review_system.db_sqlalchemy import session
import random

fake = Faker()

# Add fake users
for _ in range(10):
    user = User(
        name=fake.name(),
        mailid=fake.unique.email(),
        profile_pic=fake.image_url(),
        bio=fake.sentence()
    )
    session.add(user)
    
session.commit()

# Add fake media
media_types = ['Movie', 'WebShow', 'Song', 'Podcast']
for _ in range(20):
    media = Media(
        type=random.choice(media_types),
        name=fake.unique.sentence(nb_words=3),
        release_year=random.randint(1980, 2023),
        genre=fake.word(),
        actors=fake.name(),
        director=fake.name(),
        language=random.choice(['English', 'Hindi', 'Spanish', 'French']),
        duration=random.randint(30, 180),
        description=fake.text(),
        poster_url=fake.image_url()
    )
    session.add(media)

session.commit()

# Add fake reviews
users = session.query(User).all()
media_list = session.query(Media).all()
for _ in range(50):
    review = Review(
        user_id=random.choice(users).userid,
        media_id=random.choice(media_list).mediaId,
        rating=random.randint(1, 5),
        comment=fake.sentence()
    )
    session.add(review)

session.commit()
print("Fake data populated!")