import functools
import uuid
import redis
import time
import datetime

def single(max_processing_time: datetime.timedelta):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            lock_key=f"lock:{func.__name__}"
            print(lock_key)

            lock_value=str(uuid.uuid4())

            release_script = """
            if redis.call("GET", KEYS[1]) == ARGV[1] then
                return redis.call("DEL", KEYS[1])
            else
                return 0
            end
            """

            r=redis.Redis(host="localhost", port=6379, decode_responses=True)

            while True:
                acquired=r.set(
                    lock_key,
                    lock_value,
                    nx=True,
                    px=int(max_processing_time.total_seconds()*1000)
                )
                if acquired:
                    break

                time.sleep(0.1)
            try:
                return func(*args, **kwargs)
            finally:
                try:
                    r.eval(release_script, 1, lock_key, lock_value)
                except:
                    pass

        return wrapper
    return decorator
    


@single(max_processing_time=datetime.timedelta(minutes=2))
def process_transaction():
    time.sleep(2)

process_transaction()