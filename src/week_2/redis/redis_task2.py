import redis
import json


class RedisQueue:
    def __init__(self, queue_name="default_queue"):
        self.r=redis.Redis(host="localhost", port=6379, decode_responses=True)
        self.queue_name=queue_name

    def publish(self, msg: dict):
        self.r.rpush(self.queue_name, json.dumps(msg))

    def consume(self) -> dict:
        msg=self.r.lpop(self.queue_name)
        if msg:
            return json.loads(msg)
        return None
    
if __name__ == '__main__':
    q = RedisQueue()
    q.publish({'a': 1})
    q.publish({'b': 2})
    q.publish({'c': 3})

    assert q.consume() == {'a': 1}
    assert q.consume() == {'b': 2}
    assert q.consume() == {'c': 3}