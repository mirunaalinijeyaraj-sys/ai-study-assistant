import streamlit as st
import requests
from PyPDF2 import PdfReader
import re

st.set_page_config(page_title="AI Study Assistant", page_icon="📚")
st.title("📚 AI Study Assistant")
st.write("Upload a PDF and ask questions from it, or chat normally.")

api_key = st.sidebar.text_input("Enter your Gemini API Key", type="password")
mode = st.sidebar.selectbox(
    "Choose Tool",
    ["Ask Question", "Summarize PDF", "Generate Quiz"]
)

def ask_gemini(prompt):
    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    )
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    response = requests.post(url, json=data)
    result = response.json()

    if "candidates" not in result:
        return f"Error: {result}"

    return result["candidates"][0]["content"]["parts"][0]["text"]

def get_relevant_chunks(text, question):
    chunks = [text[i:i + 1000] for i in range(0, len(text), 1000)]
    words = set(re.findall(r"\w+", question.lower()))

    scored = []
    for chunk in chunks:
        chunk_words = set(re.findall(r"\w+", chunk.lower()))
        score = len(words & chunk_words)
        scored.append((score, chunk))

    scored.sort(key=lambda x: x[0], reverse=True)
    return "\n".join([chunk for score, chunk in scored[:3]])

pdf_text = ""
uploaded_file = st.file_uploader("Upload your study PDF", type="pdf")

if uploaded_file:
    reader = PdfReader(uploaded_file)
    for page in reader.pages:
        pdf_text += page.extract_text() or ""
    st.success("PDF uploaded successfully!")

question = st.text_input("Ask your question")

if st.button("Submit"):
    if not api_key:
        st.warning("Please enter your Gemini API Key in the sidebar.")

    elif mode == "Summarize PDF" and pdf_text:
        prompt = (
            "Summarize this study material in simple bullet points:\n"
            + pdf_text[:8000]
        )
        st.write(ask_gemini(prompt))

    elif mode == "Generate Quiz" and pdf_text:
        prompt = (
            "Create 5 multiple choice questions with answers "
            "from this material:\n" + pdf_text[:8000]
        )
        st.write(ask_gemini(prompt))

    elif pdf_text and question:
        context = get_relevant_chunks(pdf_text, question)
        prompt = (
            "Answer using only this context. "
            "If the answer is not found, say so.\n"
            f"Context:\n{context}\n"
            f"Question: {question}"
        )
        st.write(ask_gemini(prompt))

    elif question:
        prompt = (
            "You are a friendly study assistant. "
            "Answer simply with examples.\n"
            f"Question: {question}"
        )
        st.write(ask_gemini(prompt))

    else:
        st.warning("Upload a PDF or type a question.")
