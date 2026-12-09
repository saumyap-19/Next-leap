# Ro: mutual fund facts assistant

*A concept for **Groww**. Unofficial student project (NextLeap PM course). Not affiliated with or endorsed by Groww.*

> **Facts-only. No investment advice.**
> Ro answers factual questions about mutual fund schemes using only official AMC, SEBI and AMFI pages, and shows the source for every answer.

| | |
|---|---|
| **Live app (working)** | **[ro-mf-faq.onrender.com](https://ro-mf-faq.onrender.com)** · free hosting, so the first question after a quiet spell can take ~30–50 s while it wakes up |
| **Design prototype** | [Ro, clickable mobile prototype](https://claude.ai/artifact/Fw3G4hT1qkpCoRGrRkV7gn) |
| **Sources** | [`sources.csv`](sources.csv): 18 official URLs |
| **Sample Q&A** | [`sample_qa.md`](sample_qa.md) |
| **Status** | Live: real retrieval (RAG) + Gemini, inside the prototype's exact UI |

---

## 1. What Ro does

**Who it helps:** beginner investors on Groww who want quick facts · support teams answering the same MF questions again and again


- ✅ **Answers facts:** expense ratio, exit load, lock-in, minimum investment, benchmark, riskometer, how to download a statement
- ✅ **Cites every answer:** one official link plus *"Last updated from sources: \<date\>"*
- ✅ **Keeps it short:** 3 sentences max
- 🚫 **Refuses advice:** "Should I buy…?", "Which is better?" get a polite refusal plus an AMFI education link
- 🚫 **Refuses returns:** no calculating or comparing returns; links the official factsheet instead
- 🔒 **Blocks personal info:** PAN, Aadhaar, account numbers, OTPs, emails and phone numbers are never accepted or stored

---

## 2. Scope

### Fund houses (AMCs)

| AMC | Role |
|---|---|
| Nippon India Mutual Fund | **Primary scope** |
| HDFC Mutual Fund | ***Deviation:*** *added to show Ro scales across the many AMCs Groww lists* |

> ⚠️ ***Deviation from brief:*** *the brief asks for **one AMC**. I added a second (HDFC) on purpose, to show that Ro's design (AMC switcher, per-AMC FAQs) scales to more fund houses. Nippon India remains the primary scope.*

### Schemes (5 per AMC)

| Category | Nippon India | HDFC |
|---|---|---|
| Large Cap | Nippon India Large Cap Fund | HDFC Large Cap Fund |
| Flexi Cap | Nippon India Flexi Cap Fund | HDFC Flexi Cap Fund |
| Gold ETF | Nippon India ETF Gold BeES | HDFC Gold ETF |
| Retirement | Nippon India Retirement Fund – Wealth Creation | HDFC Retirement Savings Fund – Equity Plan |
| Debt | Nippon India Liquid Fund | HDFC Liquid Fund |

### Why these schemes (builder's rationale, not advice)

| Persona | Typical questions | Schemes that answer them |
|---|---|---|
| 🌱 Just starting out | "What's an expense ratio?", "Minimum investment?" | Large Cap, Flexi Cap |
| 🏖️ Planning for retirement | "What's the lock-in?" | Retirement |
| 🪙 Wants to add gold | "How do I buy a gold ETF?" | Gold ETF |
| 💧 Parking short-term money | "Exit load on a liquid fund?" | Liquid |

> *Ro never uses these personas to recommend anything. They only explain why the corpus covers these schemes.*

---

## 3. User experience

```
Home screen → Ro button (bottom right) → Ro home → Chat screen
```

| Screen | What's on it |
|---|---|
| **Ro home** | "Hey, I'm Ro" · "Facts-only. No investment advice." · AMC switcher · 4 "Try asking" cards (statement download always included) · FAQs by topic · Chat history card |
| **Chat** | Every question asked from Ro home starts a **new chat**; follow-ups inside a chat stay in that chat |
| **Chat history** | List of past chats; tap one to reopen it |
| **Groww (concept) home** | Original investing-app home (no real Groww screens or logo) with the Ro button bottom right |

**Design choices**
- Chat gets its own screen, because typing means chatting
- One question from Ro home = one new chat, like a support chat; past chats live in Chat history
- FAQs expand in place, each with a source, a date and *"Did this help?"*
- Casual, short copy for a young audience; answers stay factual

---

## 4. Sources

- **18 URLs**, all official: Nippon India MF, HDFC MF, AMFI, SEBI
- **Not used:** third-party blogs, bank sites, app back-end screenshots
- Full list: [`sources.csv`](sources.csv)

| Publisher | Count | Used for |
|---|---|---|
| Nippon India MF | 10 | Scheme pages, product notes (factsheets), statements |
| HDFC MF | 5 | Fund facts PDFs (one per scheme) |
| SEBI | 2 | Riskometer, scheme categories |
| AMFI | 1 | Investor guide (also the refusal link) |

> *The first list had 23 URLs. 5 were dropped because they couldn't be fetched automatically (an AMFI page returned 404, and 4 HDFC web pages block bots with 403). The HDFC facts come from its official fund-facts PDFs instead.*

---

## 5. How it works (architecture)

```
sources.csv (18 official URLs)
   → fetch pages / PDFs → split into ~364 chunks
   → Gemini embeddings (gemini-embedding-001) → vector index (ro_index.npy + ro_chunks.json)

User question (in the Ro chat UI)
   → guardrails: PII block · returns refusal · advice refusal
   → retrieve top 6 matching chunks (cosine similarity, filtered by AMC)
   → Gemini (flash-lite, with fallback models) answers ONLY from those chunks, ≤3 sentences, as JSON
   → answer + 1 source link + "Last updated from sources" date
```

| Part | Tech |
|---|---|
| Front end | The prototype's HTML (`index.html`), same screens: host home → Ro button → Ro home → chat → history |
| Back end | Python FastAPI (`server.py`): `POST /api/ask` |
| RAG logic | `rag.py`: retrieval, guardrails, prompts |
| Index | Built once in Google Colab (`Ro_RAG_notebook.ipynb`), saved as `ro_index.npy` + `ro_chunks.json` |
| Hosting | Render (free web service) |

## 6. Setup

**Build the index (Google Colab)**
1. Open `Ro_RAG_notebook.ipynb` in Colab
2. Add a Colab Secret `GEMINI_API_KEY` (key from Google AI Studio)
3. Run all cells. It fetches the sources, builds the index, runs the test questions and exports `ro_index.npy` + `ro_chunks.json`

**Run the app (Render)**
1. New → Web Service → Public Git Repository → this repo
2. Root directory: `Milestone4/RO MF  Chatbot`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
5. Environment variable: `GEMINI_API_KEY` = your key (never commit the key to GitHub)

**Run locally:** `pip install -r requirements.txt`, set `GEMINI_API_KEY`, then `uvicorn server:app --port 8000` and open http://localhost:8000

---

## 7. Known limits

| Limit | Why |
|---|---|
| **Free hosting is slow to wake** | Render's free plan sleeps after 15 min idle; first answer can take ~30–50 s |
| **AI can be busy** | Gemini free tier sometimes returns "overloaded" (503) or "rate limit" (429); Ro tries backup models, then asks you to retry |
| **Some HDFC web pages not used** | They block automated fetching (403); HDFC facts come from official fund-facts PDFs |
| **Expense ratio may be missing for some schemes** | AMCs publish the full TER list as Excel downloads, not in the pages Ro reads; Ro says "couldn't find" instead of guessing |
| **Minimum SIP missing for some schemes** | Not stated on the scheme pages; needs SID parsing |
| **Some HDFC riskometer levels missing** | Shown only as images in the factsheets |
| **Conflicting facts in sources** | e.g. Nippon Liquid Fund benchmark (A-I vs B-I); Gold BeES creation unit (1,20,000 vs 1,15,000 units). Ro avoids these until resolved |
| **Data freshness** | Sources checked 9 Dec 2026; factsheets update monthly |
| **Statement steps point to CAMS / KFintech** | That's where the AMC page sends investors (they're the registrars) |
| **2 AMCs only** | More can be added the same way |
| **"Open Reports" button is a mock** | ***Future scope:*** *in a real Groww build it would deep-link to the in-app statements screen* |

---

## 8. Disclaimer (used in the UI)

> **Facts-only. No investment advice.**
> Ro shares information from official AMC, SEBI and AMFI sources. It does not recommend any fund or tell you to buy, sell or hold. Please don't share personal details such as PAN, Aadhaar, OTPs or account numbers.
