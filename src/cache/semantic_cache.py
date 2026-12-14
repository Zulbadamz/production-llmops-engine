import hashlib, struct
from redis.commands.search.query import Query
from redis.exceptions import ResponseError
from src.config import THRESHOLD

def similarity(distance): return 1-float(distance)
def qualifies(distance): return similarity(distance) >= THRESHOLD - 1e-9

def vector(values): return struct.pack('<%sf' % len(values), *values)
class SemanticCache:
    def __init__(self, redis): self.redis=redis
    async def initialize(self):
        try: await self.redis.execute_command('FT.CREATE','llmcache','ON','HASH','PREFIX',1,'llm:v1:','SCHEMA','scope','TAG','embedding','VECTOR','HNSW',10,'TYPE','FLOAT32','DIM',1536,'DISTANCE_METRIC','COSINE','M',16,'EF_CONSTRUCTION',200)
        except ResponseError as e:
            if 'already exists' not in str(e).lower(): raise
    async def get(self, embedding, scope):
        q=Query('(@scope:{'+scope+'})=>[KNN 1 @embedding $vec AS distance]').sort_by('distance').return_fields('distance','response','tokens','cost','latency').dialect(2)
        result=await self.redis.ft('llmcache').search(q,query_params={'vec':vector(embedding)})
        if not result.docs: return None
        d=result.docs[0]
        if not qualifies(d.distance): return None
        return dict(response=d.response,similarity=similarity(d.distance),tokens_saved=int(d.tokens),estimated_cost_saved=float(d.cost),previous_latency_ms=float(d.latency))
    async def set(self, query, embedding, scope, response, tokens, cost, latency):
        key='llm:v1:'+hashlib.sha256((scope+query).encode()).hexdigest()
        async with self.redis.pipeline(transaction=True) as p:
            p.hset(key,mapping=dict(scope=scope,embedding=vector(embedding),response=response,tokens=tokens,cost=cost,latency=latency)); p.expire(key,86400); await p.execute()
