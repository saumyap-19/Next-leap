"""Ro web server: serves the Ro app (index.html) and a small JSON API that the app calls.
Start: uvicorn server:app --host 0.0.0.0 --port $PORT
"""
import json, os, threading
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

HERE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title='Ro API')
ENGINE = {'rag': None, 'error': None}


def _load():
    # Load the RAG engine in the background so the app page opens instantly
    try:
        import rag
        ENGINE['rag'] = rag
        print('Ro engine ready')
    except BaseException as e:  # noqa: BLE001
        ENGINE['error'] = f'{type(e).__name__}: {e}'
        print('Ro engine failed to load:', ENGINE['error'])


threading.Thread(target=_load, daemon=True).start()


class Ask(BaseModel):
    q: str
    amc: str = 'nippon'


def note(text):
    return {'kind': 'note', 'text': text}


@app.get('/')
def home():
    return FileResponse(os.path.join(HERE, 'index.html'))


@app.get('/healthz')
def health():
    return {'ready': ENGINE['rag'] is not None, 'error': ENGINE['error']}


@app.post('/api/ask')
def ask(body: Ask):
    q = (body.q or '').strip()[:500]
    rag = ENGINE['rag']
    if rag is None:
        if ENGINE['error']:
            return note('Ro isn’t set up correctly yet. (' + ENGINE['error'][:120] + ')')
        return note('Ro is waking up and reading its official sources. Please ask again in about a minute.')
    if not q:
        return note('Ask Ro a question about a fund.')
    # 1. Guardrails first (W1: answer vs refuse)
    if rag.has_pii(q):
        return note('Whoa, that looks like personal info. Ro never needs your PAN, Aadhaar, OTP or account details, so try again without them.')
    amc = rag.which_amc(q) or (body.amc if body.amc in ('nippon', 'hdfc') else 'nippon')
    if rag.is_returns(q):
        return {'kind': 'refusal', 'text': 'Ro doesn’t crunch or compare returns. The official factsheet has the real numbers.',
                'src': 'Official scheme factsheet', 'url': rag.FACTSHEETS[amc]}
    if rag.is_advice(q):
        return {'kind': 'refusal', 'text': 'That’s your call to make, so Ro won’t say buy, sell, hold or which is better. Want to learn how to compare funds yourself? AMFI’s guide is a solid start.',
                'src': 'AMFI · Understanding Mutual Funds guide', 'url': rag.EDU_LINK}
    # 2. Retrieve + generate (W3: RAG)
    try:
        ctx = rag.retrieve(q, amc)
        context = '\n\n'.join(f"[{c['id']}] ({c['publisher']} · {c['topic']})\n{c['text']}" for c in ctx)
        res = rag.client.models.generate_content(
            model=rag.CHAT_MODEL,
            contents=f'QUESTION: {q}\n\nCONTEXT:\n{context}',
            config=rag.types.GenerateContentConfig(system_instruction=rag.SYSTEM_PROMPT, temperature=0,
                                                   response_mime_type='application/json'))
        out = json.loads(res.text)
    except Exception as e:  # noqa: BLE001
        print('ask failed:', type(e).__name__, str(e)[:200])
        return note('Ro is a bit busy right now (the free AI service is overloaded). Please try again in a minute.')
    if not out.get('found') or not out.get('answer'):
        return note('Ro couldn’t find that in its official sources yet. Try asking about expense ratio, exit load, lock-in, minimum investment, benchmark, riskometer or statements.')
    c = next((c for c in ctx if c['id'] == out.get('source_id')), ctx[0])
    src = c['publisher'].replace(' (AMC)', '') + ' · ' + c['topic']
    return {'kind': 'answer', 'text': out['answer'].strip(), 'src': src, 'url': c['url'],
            'cta': 'statement' in q.lower()}
