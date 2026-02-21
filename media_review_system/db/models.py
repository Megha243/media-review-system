# SQLAlchemy models
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import declarative_base

import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'
    userid = Column(Integer, primary_key=True)
    name = Column(String)
    mailid = Column(String, unique=True)
    date_joined = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))
    is_active = Column(Integer, default=1)
    profile_pic = Column(String)
    bio = Column(String)
    reviews = relationship("Review", back_populates="user")
    favorite_genre = Column(String)


class Media(Base):
    __tablename__ = 'media'
    mediaId = Column(Integer, primary_key=True)
    type = Column(String)
    name = Column(String)
    release_year = Column(Integer)
    genre = Column(String)
    actors = Column(String)
    director = Column(String)
    language = Column(String)
    duration = Column(Integer)
    description = Column(String)
    rating_avg = Column(Float, default=0.0)
    poster_url = Column(String)
    reviews = relationship("Review", back_populates="media")

class Login(Base):
    __tablename__ = 'login'
    userid = Column(Integer, ForeignKey('users.userid'), primary_key=True)
    emailid = Column(String, unique=True)
    password = Column(String)
    last_login = Column(DateTime)
    failed_attempts = Column(Integer, default=0)
    is_locked = Column(Integer, default=0)

class Review(Base):
    __tablename__ = 'reviews'
    review_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.userid'))
    media_id = Column(Integer, ForeignKey('media.mediaId'))
    rating = Column(Integer)
    comment = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))
    is_spoiler = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    user = relationship("User", back_populates="reviews")
    media = relationship("Media", back_populates="reviews")

class FavoriteMedia(Base):
    __tablename__ = 'favorite_media'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.userid'))
    media_id = Column(Integer, ForeignKey('media.mediaId'))
