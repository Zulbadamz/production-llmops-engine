import os
from dotenv import load_dotenv
load_dotenv()
REDIS_URL = os.getenv('REDIS_URL','redis://localhost:6379/0')
THRESHOLD = float(os.getenv('SEMANTIC_CACHE_THRESHOLD','0.95'))
if not 0.95 <= THRESHOLD <= 1: raise ValueError('Invalid threshold')
