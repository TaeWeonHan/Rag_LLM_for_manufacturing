# app.py
import os
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
# 👇 이 줄이 빠져서 에러가 났던 겁니다!
from langchain.chains import RetrievalQA 
from langchain_community.chat_models import ChatOllama
from langchain.prompts import PromptTemplate

# ==========================================
# 🔑 설정 (API 키 필요 없음)
# ==========================================

# 1. 임베딩 모델 준비
print("🤖 임베딩 모델을 불러오는 중...")
embeddings = HuggingFaceEmbeddings(model_name="jhgan/ko-sbert-nli")

# 2. 저장된 벡터 DB 불러오기
if not os.path.exists("./chroma_db"):
    print("⚠️ 학습된 데이터가 없습니다! ingest.py를 먼저 실행해주세요.")
    exit()

db = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)

# 3. LLM 설정 (Ollama Llama 3.2 사용)
print("🧠 로컬 AI(Llama 3.2)를 연결 중...")
llm = ChatOllama(model="llama3.2", temperature=0)

# 4. 한국어 강제 프롬프트 설정 (이게 있어야 한국어로만 답합니다)
template = """
당신은 다이캐스팅 분야의 전문가입니다. 
아래 내용을 참고해서 질문에 대해 '한국어'로 아주 친절하고 상세하게 답변해주세요.
절대로 영어나 다른 언어를 섞어 쓰지 마세요.

참고 내용(Context): 
{context}

질문(Question): 
{question}

답변(Answer):"""

PROMPT = PromptTemplate(
    template=template, 
    input_variables=["context", "question"]
)

# 5. 질문-답변 체인 생성 (RetrievalQA 사용)
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=db.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3} 
    ),
    return_source_documents=True,
    chain_type_kwargs={"prompt": PROMPT} # 프롬프트 주입
)

# 6. 사용자 입력 및 실행
if __name__ == "__main__":
    print("\n✅ 로컬 RAG 시스템 준비 완료! (한국어 모드)")
    print("="*50)
    
    while True:
        query = input("\n🙋 질문: ")
        if query.lower() == 'q':
            break
        
        if not query.strip():
            continue
            
        print("🔍 로컬 모델이 생각하는 중...")
        
        try:
            result = qa_chain.invoke({"query": query})
            
            print(f"\n🤖 답변: {result['result']}")
            print("\n" + "-"*30)
            
            print("📄 참고한 문서 부분:")
            for i, doc in enumerate(result['source_documents']):
                source = doc.metadata.get('source', '알 수 없음')
                page = doc.metadata.get('page', 0) + 1 
                print(f"[{i+1}] 파일: {os.path.basename(source)} (Page {page})")
            print("-" * 30)
            
        except Exception as e:
            print(f"❌ 에러 발생: {e}")