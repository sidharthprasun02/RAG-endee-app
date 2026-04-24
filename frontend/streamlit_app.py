import requests
import streamlit as st

API_BASE_URL = "[localhost](http://localhost:8000/api)"

st.set_page_config(page_title="RAG with Endee", layout="wide")
st.title("RAG Document QA with Endee")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.subheader("Upload Document")
uploaded_file = st.file_uploader("Upload a PDF or TXT file", type=["pdf", "txt"])

if uploaded_file is not None:
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
    with st.spinner("Uploading and indexing document..."):
        response = requests.post(f"{API_BASE_URL}/upload", files=files, timeout=120)

    if response.status_code == 200:
        data = response.json()
        st.success(f"Uploaded: {data['filename']}")
        st.info(f"Chunks stored: {data['chunks_stored']}")
    else:
        st.error(response.text)

st.subheader("Ask Questions")
question = st.text_input("Enter your question")

if st.button("Ask") and question.strip():
    payload = {"question": question, "top_k": 4}
    with st.spinner("Searching and generating answer..."):
        response = requests.post(f"{API_BASE_URL}/ask", json=payload, timeout=120)

    if response.status_code == 200:
        data = response.json()
        st.session_state.chat_history.append({
            "question": question,
            "answer": data["answer"],
            "sources": data["sources"]
        })
    else:
        st.error(response.text)

for item in reversed(st.session_state.chat_history):
    st.markdown("---")
    st.markdown(f"**Question:** {item['question']}")
    st.markdown(f"**Answer:** {item['answer']}")

    with st.expander("Sources"):
        for src in item["sources"]:
            st.write(f"**File:** {src['filename']}")
            st.write(f"**Page:** {src.get('page_number')}")
            st.write(f"**Score:** {src['score']:.4f}")
            st.write(src["text"])
            st.markdown("---")
