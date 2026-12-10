import os
import httpx
import streamlit as st
st.set_page_config(page_title="FinSight AI",page_icon="📊",layout="wide")
st.title("FinSight AI | Financial Research")
st.caption("Single-workspace document research. Verify all claims before use.")
base=os.getenv("API_URL","http://localhost:8000")
key=st.sidebar.text_input("Workspace API key",type="password")
headers={"X-API-Key":key}
file=st.file_uploader("Upload a public financial PDF",type=["pdf"])
if file and st.button("Index document"):
    try:
        r=httpx.post(base+"/documents",headers=headers,files={"file":(file.name,file.getvalue(),"application/pdf")},timeout=180)
        r.raise_for_status()
        st.session_state.document=r.json()["document"]
        st.success("Indexed")
    except httpx.HTTPError:
        st.error("Indexing failed")
question=st.text_input("Ask a financial research question")
if st.button("Research") and question and st.session_state.get("document"):
    try:
        r=httpx.post(base+"/query",headers=headers,json={"question":question,"document":st.session_state.document},timeout=90)
        r.raise_for_status()
        result=r.json()
        if not result["claims"]:
            st.warning("Insufficient evidence")
        for claim in result["claims"]:
            st.write(claim["statement"])
            st.text(f'{claim["source"]} | page {claim["page"]}')
            st.text(claim["quote"])
        st.caption(result["notice"])
    except httpx.HTTPError:
        st.error("Research failed")
