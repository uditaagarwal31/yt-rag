"""Step 5: Streamlit search UI.

Run:  streamlit run app.py
"""
import streamlit as st

from chunking import fmt_time
from rag import answer, retrieve

st.set_page_config(page_title="Ask Masoom's Channel", page_icon="🎬")
st.title("🎬 Ask Masoom Minawala's YouTube")
st.caption("Answers come only from video transcripts, with links to the exact moment.")

question = st.text_input("Ask a question",
                         placeholder="What does she say about building a personal brand?")
mode = st.radio("Mode", ["Answer with sources", "Search clips only"], horizontal=True)

if question:
    with st.spinner("Searching transcripts..."):
        if mode == "Answer with sources":
            result = answer(question)
            st.markdown(result["answer"])
            sources = result["sources"]
        else:
            sources = retrieve(question)

    st.subheader("Sources")
    for i, s in enumerate(sources, 1):
        with st.container(border=True):
            st.markdown(f"**[{i}] {s['title']}** · [{fmt_time(s['start'])}]({s['url']}) "
                        f"· similarity {s['score']}")
            st.write(s["text"][:500] + ("..." if len(s["text"]) > 500 else ""))
            st.video(f"https://www.youtube.com/watch?v={s['video_id']}",
                     start_time=int(s["start"]))
