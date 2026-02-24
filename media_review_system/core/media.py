# Factory pattern implementation
class Movie:
    def __init__(self, **kwargs):
        self.type = 'Movie'
        self.__dict__.update(kwargs)

class WebShow:
    def __init__(self, **kwargs):
        self.type = 'WebShow'
        self.__dict__.update(kwargs)

class Song:
    def __init__(self, **kwargs):
        self.type = 'Song'
        self.__dict__.update(kwargs)

class MediaFactory:
    @staticmethod
    def create_media(media_type, **kwargs):
        if media_type.lower() == 'movie':
            return Movie(**kwargs)
        elif media_type.lower() == 'webshow':
            return WebShow(**kwargs)
        elif media_type.lower() == 'song':
            return Song(**kwargs)
        else:
            raise ValueError(f"Unknown media type: {media_type}")
        
from media_review_system.db.models import Media, Review
from media_review_system.db_sqlalchemy import session
from sqlalchemy import func

def get_media_by_id(media_id):
    media = session.query(Media).filter_by(mediaId=media_id).first()
    return media  # Returns a Media object or None

def add_media(media_type, name, release_year, genre, actors, director, language, duration, description, poster_url):
    # Check if media already exists
    existing = session.query(Media).filter_by(name=name, type=media_type).first()
    if existing:
        print(f"Media '{name}' of type '{media_type}' already exists in the database.")
        return
    # Use factory to create media object
    media_obj = MediaFactory.create_media(
        media_type,
        name=name,
        release_year=release_year,
        genre=genre,
        actors=actors,
        director=director,
        language=language,
        duration=duration,
        description=description,
        poster_url=poster_url
    )
    # Store in DB
    media = Media(
        type=media_obj.type,
        name=media_obj.name,
        release_year=media_obj.release_year,
        genre=media_obj.genre,
        actors=media_obj.actors,
        director=media_obj.director,
        language=media_obj.language,
        duration=media_obj.duration,
        description=media_obj.description,
        poster_url=media_obj.poster_url
    )
    session.add(media)
    session.commit()
    print(f"Media '{media_type}' '{name}' added successfully (via factory pattern).")

def list_media():
    media_list = session.query(Media).all()
    for media in media_list:
        avg_rating = session.query(func.avg(Review.rating)).filter_by(media_id=media.mediaId).scalar()
        if avg_rating:
            stars = "★" * int(round(avg_rating)) + "☆" * (5 - int(round(avg_rating)))
            rating_display = f"{stars} ({avg_rating:.1f}/5)"
        else:
            rating_display = "No ratings yet"
        print(f"{media.mediaId}: {media.type} - {media.name} ({media.release_year}) | Rating: {rating_display}")

def search_media(title):
    try:
        results = session.query(Media).filter(Media.name.like(f"%{title}%")).all()
        if not results:
            print(f"No media found with the title '{title}'.")
        else:
            for media in results:
                print(f"{media.mediaId}: {media.type} - {media.name} ({media.release_year}) | Genre: {media.genre} | Actors: {media.actors} | Director: {media.director} | Language: {media.language} | Duration: {media.duration} | Description: {media.description} | Poster: {media.poster_url}")
    except Exception as e:
        print(f"ERROR in search_media: {e}")
