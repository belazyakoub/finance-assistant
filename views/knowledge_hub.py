import streamlit as st

from knowledge.topics import TOPICS, search
from ui import components as ui

ui.page_header("Knowledge Hub", "Short explanations with examples and practice. Check the official text before relying on them.")
query = st.text_input("Search concepts")
area = st.selectbox("Area", ["All", *dict.fromkeys(t[1] for t in TOPICS)])
found = search(query, area)
if not found:
    st.info("No topic matches. Try another word, or ask the assistant.")
for title, _, ref, explanation, example, exercise, answer in found:
    with st.expander(f"{title} · {ref}"):
        st.write(explanation)
        st.write("**Example:** " + example)
        st.write("**Exercise:** " + exercise)
        if st.toggle("Show answer", key=title):
            st.write(answer)
st.markdown("Official sources: [IFRS Foundation](https://www.ifrs.org) · [IPSASB](https://www.ipsasb.org) · [IAASB](https://www.iaasb.org)")
if st.button("Ask the AI assistant"):
    st.switch_page("views/ai_assistant.py")
