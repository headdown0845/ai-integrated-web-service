import os
import tempfile
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

VECTOR_STORE = None
CURRENT_DOC_NAME = None


def index_document(filename: str, file_bytes: bytes):
    global VECTOR_STORE, CURRENT_DOC_NAME

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or "여기에" in api_key:
        raise ValueError(".env 파일에 GEMINI_API_KEY를 정확히 입력해 주세요.")

    suffix = os.path.splitext(filename)[1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        if suffix == ".pdf":
            loader = PyPDFLoader(tmp_path)
            docs = loader.load()
        else:
            # Windows 한글 인코딩(UTF-8 / CP949) 모두 안전하게 처리
            try:
                docs = TextLoader(tmp_path, encoding="utf-8").load()
            except Exception:
                docs = TextLoader(tmp_path, encoding="cp949").load()
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    if not docs:
        raise ValueError("문서에서 추출할 수 있는 텍스트가 없습니다.")

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)
    chunks = splitter.split_documents(docs)

    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=api_key,
    )
    VECTOR_STORE = FAISS.from_documents(chunks, embeddings)
    CURRENT_DOC_NAME = filename

    return {
        "status": "success",
        "filename": filename,
        "page_count": len(docs),
        "chunk_count": len(chunks),
    }


def answer_question(question: str):
    if VECTOR_STORE is None:
        return {
            "answer": "⚠️ 먼저 상단에서 PDF 또는 TXT 문서를 업로드하고 '벡터 DB 인덱싱'을 실행해 주세요.",
            "sources": [],
        }

    api_key = os.getenv("GEMINI_API_KEY")
    retriever = VECTOR_STORE.as_retriever(search_kwargs={"k": 4})
    retrieved_docs = retriever.invoke(question)

    context = "\n\n---\n\n".join(doc.page_content for doc in retrieved_docs)

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=0.2,
    )

    prompt = ChatPromptTemplate.from_template(
        "당신은 업로드된 문서를 기반으로 정확하게 답변하는 AI 어시스턴트입니다.\n"
        "아래 [참고 문서]의 내용만을 근거로 질문에 한국어로 답변하세요.\n"
        "문서에 나와 있지 않은 내용은 추측하지 말고 '제공된 문서에서 해당 내용을 찾을 수 없습니다.'라고 답하세요.\n\n"
        "[참고 문서]\n{context}\n\n"
        "[질문]\n{question}"
    )

    chain = prompt | llm
    response = chain.invoke({"context": context, "question": question})

    sources = []
    for doc in retrieved_docs:
        page_info = f" (p.{doc.metadata['page'] + 1})" if "page" in doc.metadata else ""
        sources.append({
            "source": f"{CURRENT_DOC_NAME}{page_info}",
            "content": doc.page_content.strip(),
        })

    return {
        "answer": response.content,
        "sources": sources,
    }