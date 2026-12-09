"""Ro: facts-only mutual fund FAQ assistant. Streamlit front end for the RAG engine in rag.py."""
import streamlit as st

st.set_page_config(page_title='Ro: mutual fund facts', page_icon='💬', layout='centered')

st.markdown('### Hey, I’m Ro 👋')
st.caption('Quick facts on Nippon India and HDFC mutual funds, from official AMC, SEBI and AMFI pages.')
st.info('**Facts-only. No investment advice.** Please don’t share PAN, Aadhaar, OTPs, account numbers, emails or phone numbers.')

@st.cache_resource(show_spinner='Ro is reading the official pages (first start takes ~5 min)...')
def load_engine():
    import rag  # downloads the pages and builds the index once per server start
    return rag

engine = load_engine()

if 'msgs' not in st.session_state:
    st.session_state.msgs = []

EXAMPLES = ['How do I download my capital gains statement from Nippon India?',
            'Exit load of Nippon India Flexi Cap Fund?',
            'Lock-in of HDFC Retirement Savings Fund?']
picked = None
if not st.session_state.msgs:
    st.write('Try asking:')
    cols = st.columns(3)
    for col, ex in zip(cols, EXAMPLES):
        if col.button(ex, use_container_width=True):
            picked = ex

for m in st.session_state.msgs:
    with st.chat_message(m['role']):
        st.markdown(m['text'])

q = st.chat_input('Ask Ro about a fund...') or picked
if q:
    st.session_state.msgs.append({'role': 'user', 'text': q})
    with st.chat_message('user'):
        st.markdown(q)
    with st.chat_message('assistant'):
        with st.spinner('Checking official sources...'):
            try:
                a = engine.answer(q)
            except Exception:
                a = 'Ro is a bit busy right now (the free AI service is overloaded). Please try again in a minute.'
        a = a.replace('\n', '  \n')
        st.markdown(a)
    st.session_state.msgs.append({'role': 'assistant', 'text': a})

st.caption('Concept for Groww. Unofficial student project (NextLeap PM course); not affiliated with or endorsed by Groww.')
