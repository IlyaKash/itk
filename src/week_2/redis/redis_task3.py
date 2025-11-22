import random
import time
import uuid
import redis

class RateLimitExceed(Exception):
    pass


class RateLimiter:
    def __init__(self):
        self.r=redis.Redis(host="localhost", port=6379, decode_responses=True)

    def test(self) -> bool:
        now=time.time()
        key="rate_limit"

        self.r.zremrangebyscore(key, 0, now-3)
        current_request=self.r.zcard(key)
        if current_request>=5:
            return False

        request_id=f"{now}_{uuid.uuid4()}"  
        self.r.zadd(key, {request_id: now})
        self.r.expire(key, 3)
        return True  

def make_api_request(rate_limiter: RateLimiter):
    if not rate_limiter.test():
        raise RateLimitExceed
    else:
        # какая-то бизнес логика
        pass


if __name__ == '__main__':
    rate_limiter = RateLimiter()

    for _ in range(50):
        time.sleep(random.randint(1, 2))

        try:
            make_api_request(rate_limiter)
        except RateLimitExceed:
            print("Rate limit exceed!")
        else:
            print("All good")

