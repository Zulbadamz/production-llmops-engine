from src.cache.semantic_cache import qualifies, similarity
from src.agent.backend import cacheable

def test_exact(): assert qualifies(0)
def test_boundary(): assert qualifies(.05)
def test_miss(): assert not qualifies(.3)
def test_distance(): assert similarity(.2)==.8
def test_dynamic(): assert not cacheable('current staging status')
def test_static(): assert cacheable('How to reset a password?')
