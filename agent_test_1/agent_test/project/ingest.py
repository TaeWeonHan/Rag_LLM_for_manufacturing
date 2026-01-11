import os
import shutil
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# ==========================================
# 📁 설정: 데이터 경로 및 파일 매핑
# ==========================================
DATA_DIR = "./data"
PERSIST_DIR = "./chroma_db"

# [중요] 파일명과 카테고리(에이전트) 매핑
# 이 설정이 있어야 ui.py에서 진단용/조치용 문서를 구분해서 검색할 수 있습니다.
DOCS_CONFIG = {
    # 🔍 진단 에이전트용 (Definitions, Causes, Standards, Logic)
    "1_variable_definition.md": "diagnosis",
    "2_fault_cause_db.md": "diagnosis",
    "5_standard_process_guidelines.md": "diagnosis",
    "6_process_judgment_criteria.md": "diagnosis",  # [New] 판단 기준
    "7_diagnosis_qa_scenarios.md": "diagnosis",     # [New] 답변 시나리오

    # 🛠️ 조치 에이전트용 (SOP, Troubleshooting)
    "3_solution_sop.md": "action",
    "4_machine_troubleshooting_manual.md": "action"
}

def ingest_docs():
    # 1. 텍스트 분할기 설정
    # (1) 마크다운 헤더 기준으로 1차 분할 (문맥 보존)
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3")
    ]
    md_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)

    # (2) 내용이 너무 길 경우를 대비한 2차 분할
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    print(f"🚀 '{DATA_DIR}' 폴더에서 문서 로드를 시작합니다...")
    
    # 데이터 폴더 확인
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"⚠️ '{DATA_DIR}' 폴더가 없어 생성했습니다. MD 파일들을 넣고 다시 실행해주세요.")
        return

    all_splits = []
    processed_files = 0

    # 2. 파일 로드 및 처리 루프
    for filename, category in DOCS_CONFIG.items():
        file_path = os.path.join(DATA_DIR, filename)
        
        if os.path.exists(file_path):
            print(f"📖 처리 중: {filename} -> [Category: {category}]")
            try:
                loader = TextLoader(file_path, encoding='utf-8')
                docs = loader.load()
                
                for doc in docs:
                    # [Step 1] 마크다운 헤더 구조로 자르기
                    md_splits = md_splitter.split_text(doc.page_content)
                    
                    # [Step 2] 너무 긴 조각은 다시 자르기
                    final_splits = text_splitter.split_documents(md_splits)

                    # [Step 3] 메타데이터(꼬리표) 달기 - 핵심!
                    for split in final_splits:
                        split.metadata["source"] = filename
                        split.metadata["category"] = category  # diagnosis 또는 action
                    
                    all_splits.extend(final_splits)
                    processed_files += 1
            except Exception as e:
                print(f"❌ 오류 발생 ({filename}): {e}")
        else:
            print(f"⚠️ 파일 없음: {filename} (건너뜀)")

    if processed_files == 0:
        print("\n❌ 처리된 파일이 없습니다. 'data' 폴더에 파일 이름이 정확한지 확인해주세요.")
        return

    # 3. 벡터 DB 초기화 및 저장
    print(f"\n🤖 총 {len(all_splits)}개의 지식 청크(Chunk)를 벡터화합니다...")
    
    # 임베딩 모델
    embeddings = HuggingFaceEmbeddings(model_name="jhgan/ko-sbert-nli")
    
    # 기존 DB 삭제 (깨끗하게 다시 만들기 위함)
    if os.path.exists(PERSIST_DIR):
        shutil.rmtree(PERSIST_DIR)
        print("🧹 기존 데이터베이스를 삭제하고 새로 구축합니다.")
        
    # DB 저장
    Chroma.from_documents(
        documents=all_splits,
        embedding=embeddings,
        persist_directory=PERSIST_DIR
    )
    
    print(f"✅ 완료! 총 {len(all_splits)}개의 데이터가 성공적으로 저장되었습니다.")
    print("👉 이제 'ui.py'를 실행하시면 됩니다.")

if __name__ == "__main__":
    ingest_docs()