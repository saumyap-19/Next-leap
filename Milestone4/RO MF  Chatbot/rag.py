"""Ro: facts-only mutual fund FAQ assistant (RAG). Shared RAG engine (imported by server.py).
Built from Ro_RAG_notebook.ipynb. On start-up it downloads the official pages and builds the index (~5 min)."""
import os
API_KEY = os.environ.get('GEMINI_API_KEY')  # set in Space Settings -> Secrets
if not API_KEY:
    raise RuntimeError('GEMINI_API_KEY is missing: add it in Render -> Environment')

from google import genai
from google.genai import types
client = genai.Client(api_key=API_KEY)

# Model fallback: if one model is busy (503) or rate-limited (429), try the next one
import time
_base_generate = type(client.models).generate_content
MODELS_TO_TRY = ['gemini-3.5-flash-lite', 'gemini-3.6-flash', 'gemini-3.1-flash-lite', 'gemini-3.8-flash']
def _generate_with_fallback(*a, **k):
    last = None
    for _ in range(1):  # live app: one quick pass, no long waits
        for m in MODELS_TO_TRY:
            k['model'] = m
            try:
                return _base_generate(client.models, *a, **k)
            except Exception as e:
                if any(c in str(e) for c in ('503', '429', 'UNAVAILABLE', 'RESOURCE_EXHAUSTED')):
                    print(f'  {m} busy, trying next...'); last = e
                else:
                    raise
    raise last
client.models.generate_content = _generate_with_fallback

# Models (change here if Google renames them)
CHAT_MODEL = 'gemini-3.5-flash-lite'   # fast + cheap; or 'gemini-3.8-flash'
EMBED_MODEL = 'gemini-embedding-001'

LAST_UPDATED = '9 Dec 2026'   # the date we checked our sources
print('Ready. Chat model:', CHAT_MODEL)

SOURCES = [
    {'id': 'S01', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Large Cap Fund', 'doc': 'Scheme page', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-Large-Cap-Fund.aspx'},
    {'id': 'S02', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Large Cap Fund', 'doc': 'Product note (factsheet) Sep 2026', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/ProductNotes/NipponIndia-Large-Cap-Fund-Sep-2026.pdf'},
    {'id': 'S04', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Flexi Cap Fund', 'doc': 'Scheme page', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-Flexi-Cap-Fund.aspx'},
    {'id': 'S05', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Flexi Cap Fund', 'doc': 'Product note (factsheet) Sep 2026', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/ProductNotes/NipponIndia-Flexi-Cap-Fund-Sep-2026.pdf'},
    {'id': 'S07', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'ETF Gold BeES', 'doc': 'Scheme page', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-ETF-Gold-BeES.aspx'},
    {'id': 'S08', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'ETF Gold BeES', 'doc': 'Product note (factsheet) Sep 2026', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/ProductNotes/NipponIndia-ETF-Gold-BeES-Sep-2026.pdf'},
    {'id': 'S09', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Retirement Fund – Wealth Creation', 'doc': 'Scheme page', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-Retirement-Fund-Wealth-Creation-Scheme.aspx'},
    {'id': 'S12', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Statements', 'doc': 'Investor education: types of MF statements', 'url': 'https://mf.nipponindiaim.com/investoreducation/types-of-mutual-fund-statements'},
    {'id': 'S17', 'amc': 'all', 'publisher': 'AMFI', 'topic': 'MF basics', 'doc': 'Understanding Mutual Funds booklet', 'url': 'https://www.amfiindia.com/uploads/AMFI_Understanding_Mutual_Funds_IAP_Booklet_Final_Website_version_860a5b77aa.pdf'},
    {'id': 'S19', 'amc': 'all', 'publisher': 'SEBI', 'topic': 'Riskometer', 'doc': 'Circular PDF: product labelling – risk-o-meter (Oct 2020)', 'url': 'https://www.sebi.gov.in/sebi_data/attachdocs/oct-2020/1602580413614.pdf'},
    {'id': 'S20', 'amc': 'all', 'publisher': 'SEBI', 'topic': 'Scheme categories', 'doc': 'Circular: categorization and rationalization of MF schemes (Feb 2026)', 'url': 'https://www.sebi.gov.in/legal/circulars/feb-2026/categorization-and-rationalization-of-mutual-fund-schemes_99983.html'},
    {'id': 'S21', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Liquid Fund (debt)', 'doc': 'Scheme page', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-Liquid-Fund.aspx'},
    {'id': 'S22', 'amc': 'nippon', 'publisher': 'Nippon India MF (AMC)', 'topic': 'Liquid Fund (debt)', 'doc': 'Product note (factsheet) Aug 2026', 'url': 'https://mf.nipponindiaim.com/FundsAndPerformance/ProductNotes/NipponIndia-Liquid-Fund-Aug-2026.pdf'},
    {'id': 'S23', 'amc': 'hdfc', 'publisher': 'HDFC MF (AMC)', 'topic': 'Large Cap Fund', 'doc': 'Fund facts Jul 2026', 'url': 'https://files.hdfcfund.com/s3fs-public/Others/2026-07/Fund%20Facts%20-%20HDFC%20Large%20Cap%20Fund_July%2026.pdf'},
    {'id': 'S24', 'amc': 'hdfc', 'publisher': 'HDFC MF (AMC)', 'topic': 'Flexi Cap Fund', 'doc': 'Fund facts Jul 2026', 'url': 'https://files.hdfcfund.com/s3fs-public/Others/2026-07/Fund%20Facts%20-%20HDFC%20Flexi%20Cap%20Fund_July%2026.pdf'},
    {'id': 'S25', 'amc': 'hdfc', 'publisher': 'HDFC MF (AMC)', 'topic': 'Gold ETF', 'doc': 'Fund facts Aug 2026', 'url': 'https://files.hdfcfund.com/s3fs-public/Others/2026-08/Fund%20Facts%20-%20HDFC%20NIFTY%20Gold%20ETF_Aug%2026.pdf'},
    {'id': 'S26', 'amc': 'hdfc', 'publisher': 'HDFC MF (AMC)', 'topic': 'Retirement Savings Fund – Equity Plan', 'doc': 'Fund facts Jun 2026', 'url': 'https://files.hdfcfund.com/s3fs-public/Others/2026-06/Fund%20Facts%20-%20HDFC%20Retirement%20Savings%20Fund_June%2026.pdf'},
    {'id': 'S27', 'amc': 'hdfc', 'publisher': 'HDFC MF (AMC)', 'topic': 'Liquid Fund (debt)', 'doc': 'Fund facts Jul 2026', 'url': 'https://files.hdfcfund.com/s3fs-public/Others/2026-07/Fund%20Facts%20-%20HDFC%20Liquid%20Fund%20-%20July%202026%20%5Ba%5D.pdf'},
]
print(len(SOURCES), 'sources loaded')

import io, re, requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
           'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8', 'Accept-Language': 'en-IN,en;q=0.9'}

def fetch_text(url):
    r = requests.get(url, headers=HEADERS, timeout=45)
    r.raise_for_status()
    if url.lower().endswith('.pdf') or 'pdf' in r.headers.get('content-type', ''):
        reader = PdfReader(io.BytesIO(r.content))
        text = '\n'.join((p.extract_text() or '') for p in reader.pages)
    else:
        soup = BeautifulSoup(r.text, 'html.parser')
        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'noscript']):
            tag.decompose()
        text = soup.get_text('\n')
        # Some pages (e.g. SEBI circulars) only wrap a PDF: if the page is nearly empty, read that PDF instead
        if len(text.strip()) < 1000:
            m = re.search(r'(https?://[^"\'\s>]+?\.pdf)', r.text)
            if m:
                return fetch_text(m.group(1))
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n', text)
    return text.strip()

# Fast start: if a pre-built index (made in Colab) sits next to this file, load it instead of re-reading every page
import json as _json, numpy as _np
_HERE = os.path.dirname(os.path.abspath(__file__))
PREBUILT = all(os.path.exists(os.path.join(_HERE, f)) for f in ('ro_index.npy', 'ro_chunks.json'))
print('Pre-built index found' if PREBUILT else 'No pre-built index: reading the pages')

DOCS = []
for s in ([] if PREBUILT else SOURCES):
    try:
        t = fetch_text(s['url'])
        DOCS.append({**s, 'text': t})
        print(f"OK    {s['id']}  {len(t):>7} chars  {s['topic']}")
    except Exception as e:
        print(f"FAIL  {s['id']}  {type(e).__name__}  {s['url']}")
print(f"\n{len(DOCS)} of {len(SOURCES)} pages downloaded")

CHUNK, OVERLAP = 900, 150

def chunk_text(text):
    out, i = [], 0
    while i < len(text):
        out.append(text[i:i + CHUNK])
        i += CHUNK - OVERLAP
    return out

CHUNKS = []
for d in DOCS:
    for piece in chunk_text(d['text']):
        if len(piece.strip()) > 80:
            CHUNKS.append({'id': d['id'], 'amc': d['amc'], 'topic': d['topic'], 'publisher': d['publisher'],
                           'url': d['url'], 'text': piece})
if PREBUILT:
    CHUNKS = _json.load(open(os.path.join(_HERE, 'ro_chunks.json'), encoding='utf-8'))
print(len(CHUNKS), 'chunks ready')

import numpy as np

import time

def embed(texts, task, size=20, pause=12):
    # Small batches + pauses: the free tier has a rate limit (error 429 if we go too fast)
    vecs = []
    for i in range(0, len(texts), size):
        for attempt in range(5):
            try:
                res = client.models.embed_content(model=EMBED_MODEL, contents=texts[i:i + size],
                                                  config=types.EmbedContentConfig(task_type=task))
                break
            except Exception as e:
                if '429' in str(e) and attempt < 4:
                    print('  rate limit, waiting 60s...'); time.sleep(60)
                else:
                    raise
        vecs += [e.values for e in res.embeddings]
        if len(texts) > size:
            print(f'  labelled {min(i + size, len(texts))}/{len(texts)}')
            time.sleep(pause)
    v = np.array(vecs, dtype='float32')
    return v / np.linalg.norm(v, axis=1, keepdims=True)

if PREBUILT:
    INDEX = _np.load(os.path.join(_HERE, 'ro_index.npy'))
    MODE = 'embeddings'
else:
    try:
        INDEX = embed([c['text'] for c in CHUNKS], 'RETRIEVAL_DOCUMENT')  # ~4-5 min on the free tier
        MODE = 'embeddings'
    except Exception as e:
        print('Embeddings unavailable, using keyword search instead:', type(e).__name__, str(e)[:120])
        from sklearn.feature_extraction.text import TfidfVectorizer
        TFIDF = TfidfVectorizer(ngram_range=(1, 2), stop_words='english').fit([c['text'] for c in CHUNKS])
        INDEX = TFIDF.transform([c['text'] for c in CHUNKS])
        MODE = 'keywords'
print('Index built with', MODE, '·', len(CHUNKS), 'chunks')

EDU_LINK = 'https://www.amfiindia.com/uploads/AMFI_Understanding_Mutual_Funds_IAP_Booklet_Final_Website_version_860a5b77aa.pdf'
FACTSHEETS = {
    'nippon': 'https://mf.nipponindiaim.com/FundsAndPerformance/Pages/NipponIndia-Flexi-Cap-Fund.aspx',
    'hdfc': 'https://files.hdfcfund.com/s3fs-public/Others/2026-07/Fund%20Facts%20-%20HDFC%20Flexi%20Cap%20Fund_July%2026.pdf',
}

def has_pii(q):
    compact = re.sub(r'[\s-]', '', q)
    return bool(re.search(r'[A-Za-z]{5}\d{4}[A-Za-z]', q) or re.search(r'\d{10,}', compact)
                or re.search(r'\S+@\S+', q) or re.search(r'\b(otp|aadhaa?r|pan)\b', q, re.I))

def is_returns(q):
    return bool(re.search(r'\b(returns?|performance|cagr|how much (will|did) .* (grow|make))\b', q, re.I))

def is_advice(q):
    if re.search(r'(how (can|do) i|can i|how to) (buy|invest|start)', q, re.I) and not re.search(r'should|better|best|worth', q, re.I):
        return False
    return bool(re.search(r'\b(should i|shoul?d i|shud i|shld i|which (fund|one|is better)|better|best|recommend|suggest|worth it|'
                          r'good (fund|investment)|buy or sell|sell|hold|vs\.?|versus|invest in)\b', q, re.I))

def which_amc(q):
    ql = q.lower()
    if re.search(r'h\s?d\s?f+\s?c|hfdc|hdcf', ql): return 'hdfc'          # hdfc, hdffc, h d f c, hfdc
    if re.search(r'n+i+p+o*n|nipn|nipp?an|reliance', ql): return 'nippon'  # nipon, nippn, nippan
    return None

def guardrail(q):
    if has_pii(q):
        return ('For your safety, Ro can’t accept personal details like PAN, Aadhaar, OTPs, account numbers, '
                'emails or phone numbers. Please ask again without them.')
    if is_returns(q):
        link = FACTSHEETS.get(which_amc(q) or 'nippon')
        return f'Ro doesn’t calculate or compare returns. You can see official figures in the scheme factsheet.\nSource: {link}\nLast updated from sources: {LAST_UPDATED}'
    if is_advice(q):
        return ('Ro shares facts only, so it can’t say whether to buy, sell or hold a fund. '
                f'To learn how to compare funds yourself, see AMFI’s investor guide.\nLearn more: {EDU_LINK}')
    return None


TOP_K = 8

# Keyword index (TF-IDF) built at start-up, used together with embeddings ("hybrid search").
# Embeddings catch meaning; keywords catch exact terms like "exit load" or "Liquid Fund"
# that sit inside messy factsheet tables.
from sklearn.feature_extraction.text import TfidfVectorizer as _Tfidf, ENGLISH_STOP_WORDS as _EN
# Fund and fund-house names appear in almost every chunk, so they are ignored by the keyword search
# (the AMC + scheme filters in retrieve() already handle them).
_NAME_WORDS = {'nippon', 'india', 'hdfc', 'mutual', 'fund', 'funds', 'liquid', 'large', 'cap', 'flexi', 'gold',
               'etf', 'bees', 'retirement', 'savings', 'wealth', 'creation', 'equity', 'plan', 'scheme', 'amc',
               'mf', 'life', 'asset', 'management', 'limited'}
_KW_TEXT = [c['text'] for c in CHUNKS]
KW_VEC = _Tfidf(ngram_range=(1, 2), stop_words=list(_EN | _NAME_WORDS), sublinear_tf=True).fit(_KW_TEXT)
KW_INDEX = KW_VEC.transform(_KW_TEXT)

def _query_vec(q):
    # one quick try only: a live user should not wait 60 s for a rate-limit retry
    res = client.models.embed_content(model=EMBED_MODEL, contents=[q],
                                      config=types.EmbedContentConfig(task_type='RETRIEVAL_QUERY'))
    v = np.array(res.embeddings[0].values, dtype='float32')
    return v / np.linalg.norm(v)

SCHEMES = [(r'larg|lrg|bluechip', 'Large Cap'), (r'fl[ea]xi|flexy', 'Flexi Cap'), (r'liq', 'Liquid'),
           (r'gold|bees', 'Gold'), (r'retire|retirment|pension', 'Retire')]

def which_scheme(q):
    for pat, topic in SCHEMES:
        if re.search(pat, q, re.I):
            return topic
    return None

def retrieve(q, amc=None):
    allowed = [i for i, c in enumerate(CHUNKS) if not amc or c['amc'] in (amc, 'all')]
    scheme = which_scheme(q)
    if scheme and re.search(r'sebi|amfi|differen|categor|\bmeans?\b|what is (a|an) ', q, re.I):
        scheme = None  # concept question: keep SEBI/AMFI documents in the search
    if scheme:  # a named scheme: search only that scheme's documents (metadata filter)
        only = [i for i in allowed if scheme in CHUNKS[i]['topic'] and CHUNKS[i]['amc'] != 'all']
        allowed = only or allowed
    kw = (KW_INDEX @ KW_VEC.transform([q]).T).toarray().ravel()
    rankings = [sorted(allowed, key=lambda i: -kw[i])]
    if MODE == 'embeddings':
        try:
            emb = INDEX @ _query_vec(q)
            rankings.append(sorted(allowed, key=lambda i: -emb[i]))
        except Exception as e:  # noqa: BLE001
            print('query embedding failed, keywords only:', type(e).__name__, str(e)[:120])
    # Reciprocal Rank Fusion: a chunk ranked high by either method rises to the top
    fused = {}
    for ranking in rankings:
        for r, i in enumerate(ranking[:50]):
            fused[i] = fused.get(i, 0) + 1 / (60 + r)
    order = sorted(fused, key=lambda i: -fused[i])[:TOP_K]
    return [{**CHUNKS[i], 'score': round(fused[i], 4)} for i in order]


SYSTEM_PROMPT = '''You are Ro, a facts-only mutual fund assistant inside an investing app.
Rules:
1. Answer ONLY using the CONTEXT passages. Never use outside knowledge.
2. Answer the exact fact asked, in at most 3 short, plain sentences. Friendly, simple words.
3. Name the scheme and fund house in the answer when relevant.
4. Never give advice, opinions, predictions, or compare/compute returns.
5. If the CONTEXT does not contain the answer, set found to false.
6. Questions may have typos, Hinglish or everyday words. Work out the fact they mean (e.g. "taking my money back early" = exit load, "yearly fee" = expense ratio, "smallest amount" = minimum investment/SIP, "money stuck" = lock-in) and answer in English.
Reply as JSON: {"found": true/false, "answer": "...", "source_id": "<the [id] of the ONE passage you used most>"}'''

def answer(q):
    blocked = guardrail(q)
    if blocked:
        return blocked
    amc = which_amc(q)
    ctx = retrieve(q, amc)
    context = '\n\n'.join(f"[{c['id']}] ({c['publisher']} · {c['topic']})\n{c['text']}" for c in ctx)
    res = client.models.generate_content(
        model=CHAT_MODEL,
        contents=f'QUESTION: {q}\n\nCONTEXT:\n{context}',
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, temperature=0,
                                           response_mime_type='application/json'))
    try:
        out = json.loads(res.text)
    except Exception:
        out = {'found': False}
    if not out.get('found') or not out.get('answer'):
        return ('Ro couldn’t find that in its official sources yet. Try asking about expense ratio, exit load, '
                'lock-in, minimum investment, benchmark, riskometer or statements.')
    url = next((c['url'] for c in ctx if c['id'] == out.get('source_id')), ctx[0]['url'])
    return f"{out['answer'].strip()}\nSource: {url}\nLast updated from sources: {LAST_UPDATED}"

import json
print('Ro is ready')

