import redis
import pickle

try:
    r = redis.Redis(host='localhost', port=6379, db=0)
    r.ping()
    redis_available = True
except Exception:
    redis_available = False

def cache_set(key, value, expire=300):
    if redis_available:
        r.set(key, pickle.dumps(value), ex=expire)

def cache_get(key):
    if redis_available:
        data = r.get(key)
        if data:
            return pickle.loads(data)
    return None 