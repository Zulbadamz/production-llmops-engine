import hashlib, re, time
from openai import AsyncOpenAI
from src.telemetry.tracing import tracer
from src.agent.tools import service_status
POLICY='Answer only using this fictional policy: staging Kubernetes access requires a manager-approved IT ticket. Password resets use the internal self-service portal. Otherwise say information unavailable.'
def cacheable(message):
    # Restrict caching to public, static policy topics; no personalized or dynamic requests.
    return bool(re.fullmatch(r'[a-zA-Z ?]+',message)) and not re.search(r'\b(my|me|i|today|now|current|status|latest|time|yesterday|tomorrow|user|account)\b',message,re.I) and bool(re.search(r'password|staging|kubernetes|k8s',message,re.I))
async def chat(cache,message,session_id,force_refresh=False):
    start=time.perf_counter(); client=AsyncOpenAI(); scope=hashlib.sha256((session_id+POLICY+'gpt-4o-mini').encode()).hexdigest(); eligible=cacheable(message); embedding=None
    with tracer.start_as_current_span('agent.run') as root:
        root.set_attribute('session.hash',scope)
        with tracer.start_as_current_span('cache.lookup') as span:
            if eligible:
                with tracer.start_as_current_span('embedding'):
                    emb=await client.embeddings.create(model='text-embedding-3-small',input=message); embedding=emb.data[0].embedding
                hit=None if force_refresh else await cache.get(embedding,scope)
                if hit:
                    span.set_attribute('cache.hit',True); root.set_attribute('cache.hit',True)
                    return dict(**hit,cached=True,latency_ms=(time.perf_counter()-start)*1000,trace_id=format(root.get_span_context().trace_id,'032x'),cost_usd=0.0)
            span.set_attribute('cache.hit',False)
        tool=''
        if 'status' in message.lower():
            with tracer.start_as_current_span('tool.execution') as span:
                span.set_attribute('tool.name','service_status'); tool=service_status()
        with tracer.start_as_current_span('llm.generation') as span:
            result=await client.chat.completions.create(model='gpt-4o-mini',temperature=0,messages=[{'role':'system','content':POLICY+' '+tool},{'role':'user','content':message}]); answer=result.choices[0].message.content or ''; u=result.usage; cost=(u.prompt_tokens*.15+u.completion_tokens*.60)/1e6
            for k,v in dict(prompt_tokens=u.prompt_tokens,completion_tokens=u.completion_tokens,cost_usd=cost).items(): span.set_attribute(k,v)
        latency=(time.perf_counter()-start)*1000
        if eligible: await cache.set(message,embedding,scope,answer,u.total_tokens,cost,latency)
        return dict(response=answer,cached=False,latency_ms=latency,cost_usd=cost,tokens_saved=0,trace_id=format(root.get_span_context().trace_id,'032x'))
