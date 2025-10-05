# RAG 및 벡터 데이터베이스 프로젝트

프로덕션 준비가 완료된 RAG(검색 증강 생성)와 다중 벡터 데이터베이스 지원을 갖춘 Python 프로젝트입니다. 포괄적인 테스팅, 로깅 및 전문적인 개발 도구를 제공합니다.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Linting: ruff](https://img.shields.io/badge/linting-ruff-red.svg)](https://github.com/astral-sh/ruff)

---

## 목차

- [기능](#기능)
- [빠른 시작](#빠른-시작)
- [설치](#설치)
- [API 문서](#api-문서)
- [개발](#개발)
- [테스팅](#테스팅)
- [프로젝트 구조](#프로젝트-구조)
- [설정](#설정)
- [최근 개선사항](#최근-개선사항)
- [기여](#기여)
- [라이선스](#라이선스)

---

## 기능

### 핵심 기능
- 🚀 **FastAPI REST API** - 자동 문서화가 포함된 프로덕션 준비 API
- 🗄️ **다중 벡터 데이터베이스** - ChromaDB, Qdrant, Pinecone 지원
- 🤖 **유연한 LLM 지원** - Google Gemini, OpenAI
- 📄 **문서 처리** - PDF, TXT, DOCX, Markdown, URL
- 🔍 **RAG 파이프라인** - 완전한 검색 증강 생성
- 💾 **영구 저장소** - 자동 컬렉션 영속성
- 💬 **컨텍스트 및 세션 관리** - SQLite 기반 대화 추적
- 📊 **쿼리 분석** - 내장 프롬프트/응답 로깅 및 통계

### 프로덕션 기능
- ✅ **포괄적인 테스팅** - pytest를 사용한 단위 및 통합 테스트
- 📊 **구조화된 로깅** - JSON 및 텍스트 형식 지원
- 🔒 **보안** - 설정 가능한 CORS, 환경 기반 설정
- 🛠️ **코드 품질** - Black, Ruff, MyPy, pre-commit 훅
- 📝 **타입 힌트** - 전체 타입 어노테이션 지원
- 🔧 **설정 관리** - pydantic을 사용한 중앙 집중식 설정
- 🗃️ **이중 데이터베이스 아키텍처** - 벡터용 ChromaDB, 애플리케이션 데이터용 SQLite

---

## 빠른 시작

### 사전 요구사항
- Python 3.9 이상
- pip (Python 패키지 관리자)
- 가상 환경 (권장)

### 1. 클론 및 설정

```bash
# 저장소 클론
git clone <repository-url>
cd rag_vectordb_project

# 가상 환경 생성
python -m venv venv

# 가상 환경 활성화
# Linux/Mac의 경우:
source venv/bin/activate
# Windows의 경우:
venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt
```

### 2. 환경 설정

```bash
# 환경 템플릿 복사
cp .env.example .env

# .env 파일을 편집하고 API 키 추가
# 최소 필수: GOOGLE_API_KEY
```

### 3. API 실행

```bash
# Python 사용
python -m src.api.main

# 또는 Makefile 사용
make run

# 자동 재로드를 사용하는 개발 모드
make dev
```

API는 `http://localhost:8000`에서 사용할 수 있습니다

### 4. 대화형 문서

Swagger UI는 `http://localhost:8000/docs`에서 확인하세요

---

## 설치

### 기본 설치

```bash
pip install -r requirements.txt
```

### 개발 설치

```bash
# 개발 도구와 함께 설치
pip install -r requirements-dev.txt

# 또는 pyproject.toml 사용
pip install -e ".[dev]"

# pre-commit 훅 설정
pre-commit install
```

### 환경 설정

`.env.example`을 기반으로 `.env` 파일 생성:

```bash
# Gemini LLM에 필수
GOOGLE_API_KEY=your_api_key_here

# 선택사항: OpenAI용
OPENAI_API_KEY=your_openai_key_here

# 서버 설정
HOST=0.0.0.0
PORT=8000

# CORS 설정 (쉼표로 구분)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# 로깅
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### 다양한 벡터 스토어 사용

#### ChromaDB (기본 - 로컬)
추가 설정 불필요. 데이터는 `./chroma_db/`에 저장됩니다

#### Qdrant (로컬 또는 원격)
```bash
# Docker로 Qdrant를 로컬에서 실행
docker run -p 6333:6333 qdrant/qdrant

# .env 업데이트
VECTOR_STORE_TYPE=qdrant
```

#### Pinecone (클라우드)
```bash
# https://www.pinecone.io/ 에서 가입
# API 키를 받아 .env에 추가
VECTOR_STORE_TYPE=pinecone
PINECONE_API_KEY=your_pinecone_key
```

---

## API 문서

### 기본 URL
```
http://localhost:8000
```

### 빠른 참조

| 엔드포인트 | 메서드 | 목적 |
|----------|--------|---------|
| `/health` | GET | 헬스 체크 |
| `/collections` | POST | 컬렉션 생성 (선택사항) |
| `/collections` | GET | 컬렉션 목록 |
| `/collections/{name}` | DELETE | 컬렉션 삭제 |
| `/documents` | POST | 텍스트/파일/URL 추가 (컬렉션 자동 생성) |
| `/query` | POST | 질문하기 |

### 1. 문서 추가 (텍스트, 파일 또는 URL)

**POST /documents**

주요 통합 엔드포인트 - 텍스트, 파일, URL 또는 모든 조합을 지원합니다!

#### 텍스트 추가

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'texts=["Python은 훌륭합니다.", "AI는 놀랍습니다."]'
```

#### 파일 업로드

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F "files=@document.pdf" \
  -F "files=@notes.txt"
```

#### URL 가져오기

```bash
curl -X POST "http://localhost:8000/documents" \
  -F "collection=my_docs" \
  -F 'urls=["https://example.com/article"]'
```

#### 매개변수

| 필드 | 타입 | 필수 | 기본값 | 설명 |
|-------|------|----------|---------|-------------|
| collection | 문자열 | ✅ 예 | - | 컬렉션 이름 |
| texts | JSON 배열 | ⚠️ 하나 필수 | null | `["text1", "text2"]` |
| files | 파일 | ⚠️ 하나 필수 | null | PDF, TXT, DOCX, MD |
| urls | JSON 배열 | ⚠️ 하나 필수 | null | `["https://url1.com"]` |
| metadatas | JSON 배열 | ❌ 아니오 | null | `[{"key": "val"}]` |
| chunk_size | 정수 | ❌ 아니오 | 1000 | 청크 크기 (100-4000) |
| chunk_overlap | 정수 | ❌ 아니오 | 200 | 오버랩 (0-1000) |

**참고:** `texts`, `files` 또는 `urls` 중 하나 이상을 제공해야 합니다.

### 2. 쿼리 (질문하기)

**POST /query**

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "collection": "my_docs",
    "question": "Python이 무엇인가요?",
    "k": 4,
    "return_sources": true
  }'
```

#### 매개변수

| 필드 | 타입 | 필수 | 기본값 | 설명 |
|-------|------|----------|---------|-------------|
| collection | 문자열 | ✅ 예 | - | 쿼리할 컬렉션 |
| question | 문자열 | ✅ 예 | - | 질문 |
| k | 정수 | ❌ 아니오 | 4 | 검색할 청크 수 |
| return_sources | 불린 | ❌ 아니오 | false | 소스 문서 반환 |
| session_id | 문자열 | ❌ 아니오 | null | 대화 컨텍스트 추적용 세션 ID |

### 3. 완전한 워크플로우 예제

```bash
# 1. 문서 추가 - 텍스트, 파일 및 URL
curl -X POST "http://localhost:8000/documents" \
  -F "collection=knowledge" \
  -F 'texts=["FastAPI는 빠릅니다.", "Python은 쉽습니다."]' \
  -F 'urls=["https://fastapi.tiangolo.com/"]' \
  -F "files=@guide.pdf"

# 2. 질문하기
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"collection": "knowledge", "question": "FastAPI가 무엇인가요?"}'

# 3. 컬렉션 목록
curl -X GET "http://localhost:8000/collections"

# 4. 완료 후 삭제
curl -X DELETE "http://localhost:8000/collections/knowledge"
```

### Python 클라이언트 예제

```python
import requests

# 문서 추가
requests.post("http://localhost:8000/documents", data={
    "collection": "docs",
    "texts": '["Python은 최고입니다!"]'
})

# 파일 업로드
files = {"files": open("document.pdf", "rb")}
requests.post("http://localhost:8000/documents",
    data={"collection": "docs"},
    files=files
)

# 쿼리
response = requests.post("http://localhost:8000/query", json={
    "collection": "docs",
    "question": "이것이 무엇에 관한 것인가요?",
    "return_sources": True
})
print(response.json()["answer"])
```

### 영속성

✅ **모든 것이 자동으로 유지됩니다!**
- 컬렉션은 서버 재시작 후에도 유지됩니다
- 문서와 벡터는 `./chroma_db/`에 저장됩니다
- 수동 백업이 필요 없습니다

---

## 데이터베이스 아키텍처

### 이중 데이터베이스 시스템

이 프로젝트는 최적의 성능과 관심사 분리를 위해 **이중 데이터베이스 아키텍처**를 사용합니다:

```
┌─────────────────────────────────────────────────────────┐
│                    애플리케이션 레이어                      │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────────┐    ┌─────────────────────┐   │
│  │   ChromaDB SQLite    │    │  앱 SQLite DB       │   │
│  │  (./chroma_db/)      │    │  (./sqlite/)        │   │
│  ├──────────────────────┤    ├─────────────────────┤   │
│  │ • 벡터 임베딩         │    │ • 컨텍스트          │   │
│  │ • 컬렉션             │    │ • 프롬프트/응답      │   │
│  │ • 문서 청크          │    │ • 세션              │   │
│  │ • 유사도 검색        │    │ • 쿼리 히스토리      │   │
│  └──────────────────────┘    └─────────────────────┘   │
│         (읽기 전용)              (읽기/쓰기)             │
└─────────────────────────────────────────────────────────┘
```

### 왜 두 개의 데이터베이스인가?

| 측면 | ChromaDB (`./chroma_db/`) | 앱 데이터베이스 (`./sqlite/`) |
|--------|---------------------------|----------------------------|
| **목적** | 벡터 임베딩 | 애플리케이션 데이터 |
| **액세스** | ChromaDB API를 통해 | 직접 SQLite |
| **관리자** | ChromaDB 라이브러리 | 애플리케이션 |
| **포함 내용** | 벡터, 컬렉션 | 컨텍스트, 프롬프트, 로그 |
| **성능** | 유사도 검색에 최적화 | 구조화된 쿼리에 최적화 |
| **안전성** | 직접 수정 금지 | 완전한 제어 |

### 애플리케이션 데이터베이스 사용

```python
from src.database.app_database import AppDatabase

# 초기화 (./sqlite/data.sqlite3 생성)
db = AppDatabase()

# 대화 컨텍스트 저장
db.save_context(
    session_id="user123",
    context="사용자가 머신러닝에 대해 질문했습니다",
    metadata={"source": "chat", "language": "ko"}
)

# LLM 프롬프트/응답 로깅
db.save_prompt(
    prompt="머신러닝이 무엇인가요?",
    response="머신러닝은 AI의 하위 집합입니다...",
    model="gemini-2.0-flash",
    tokens_used=150,
    duration_ms=230
)

# RAG 쿼리 로깅
db.log_query(
    collection_name="my_docs",
    query="신경망",
    k=4,
    results_count=4,
    duration_ms=45
)

# 통계 얻기
stats = db.get_prompt_stats()
print(f"총 프롬프트: {stats['total_prompts']}")
print(f"총 사용 토큰: {stats['total_tokens_used']}")
```

### ChromaDB의 SQLite 액세스 (고급)

```python
from src.utils.chromadb_helper import ChromaDBHelper

helper = ChromaDBHelper()

# 컬렉션 나열
collections = helper.list_all_collections()

# 컬렉션 통계 얻기
stats = helper.get_collection_stats("my_collection")

# 문서 내보내기
docs = helper.get_all_documents_from_collection("my_collection")

# 데이터베이스 백업
helper.backup_database("./backups/chroma_backup.sqlite3")
```

### 예제

```bash
# 애플리케이션 데이터베이스 사용 예제
python examples/app_database_usage.py

# ChromaDB SQLite 액세스 예제
python examples/chromadb_sqlite_access.py

# RAG 데이터베이스 로깅 예제
python examples/rag_with_database_logging.py
```

### 더 알아보기

- **[CHROMADB_SQLITE_GUIDE.md](CHROMADB_SQLITE_GUIDE.md)** - ChromaDB SQLite 액세스 완전 가이드
- **[QUICK_ANSWER.md](QUICK_ANSWER.md)** - 성능 FAQ
- **[docs/SQLITE_PERFORMANCE_ANALYSIS.md](docs/SQLITE_PERFORMANCE_ANALYSIS.md)** - 상세 성능 분석
- **[docs/RAG_DATABASE_INTEGRATION.md](docs/RAG_DATABASE_INTEGRATION.md)** - RAG 데이터베이스 통합 가이드

---

## 개발

### 개발 명령어

```bash
# 테스트 실행
make test              # 모든 테스트
make test-unit         # 단위 테스트만
make test-integration  # 통합 테스트만
make coverage          # 커버리지 리포트와 함께

# 코드 품질
make lint              # 린터 실행
make format            # 코드 자동 포맷

# 애플리케이션 실행
make run               # 프로덕션 모드
make dev               # 자동 재로드를 사용하는 개발 모드

# 정리
make clean             # 생성된 파일 제거
```

### 코드 품질 도구

- **Black**: 코드 포맷터 (라인 길이: 100)
- **Ruff**: 빠른 Python 린터
- **MyPy**: 정적 타입 검사기
- **isort**: import 정렬기
- **pre-commit**: 자동 git 훅

### Pre-commit 훅

```bash
# 훅 설치
pre-commit install

# 수동 실행
pre-commit run --all-files
```

---

## 테스팅

### 테스트 실행

```bash
# 모든 테스트
pytest

# 커버리지와 함께
pytest --cov=src --cov-report=html

# Makefile 사용
make test
make coverage
```

### 포괄적인 기능 테스트

```bash
# API 서버 시작 (터미널 1)
python src/api/main.py

# 모든 기능 테스트 (터미널 2)
bash quick_test.sh

# 또는 전체 테스트 스위트
bash test_all_features.sh

# 데이터베이스 로깅 검증
python3 verify_database_logging.py
```

### 테스트 구조

- `tests/test_api_*.py` - API 엔드포인트 테스트
- `tests/test_rag_pipeline.py` - RAG 파이프라인 테스트
- `tests/test_vector_stores.py` - 벡터 스토어 테스트
- `tests/conftest.py` - 테스트 픽스처
- `quick_test.sh` - 빠른 기능 테스트
- `test_all_features.sh` - 포괄적인 기능 테스트
- `verify_database_logging.py` - 데이터베이스 로깅 검증

### 테스트 마커

```bash
# 단위 테스트만
pytest -m unit

# 통합 테스트만
pytest -m integration

# 느린 테스트
pytest -m slow
```

---

## 프로젝트 구조

```
rag_vectordb_project/
├── src/
│   ├── api/                    # FastAPI 애플리케이션
│   │   ├── routes/             # API 라우트 핸들러
│   │   │   ├── health.py       # 헬스 체크
│   │   │   ├── collections.py  # 컬렉션 관리
│   │   │   ├── documents.py    # 문서 업로드
│   │   │   └── queries.py      # 쿼리 처리
│   │   ├── services/           # 비즈니스 로직
│   │   │   ├── rag_service.py  # RAG 작업
│   │   │   ├── document_service.py
│   │   │   └── query_service.py
│   │   ├── main.py             # FastAPI 앱
│   │   ├── models.py           # Pydantic 모델
│   │   ├── dependencies.py     # 의존성 주입
│   │   └── persistence.py      # 데이터 영속성
│   ├── vector_stores/          # 벡터 데이터베이스 구현
│   │   ├── base.py             # 추상 베이스 클래스
│   │   ├── chromadb.py         # ChromaDB 구현
│   │   ├── qdrant.py           # Qdrant 구현
│   │   ├── pinecone.py         # Pinecone 구현
│   │   └── factory.py          # 팩토리 패턴
│   ├── database/               # 애플리케이션 데이터베이스
│   │   ├── __init__.py
│   │   └── app_database.py     # 컨텍스트/프롬프트/로그용 SQLite
│   ├── utils/                  # 유틸리티 모듈
│   │   ├── __init__.py
│   │   └── chromadb_helper.py  # ChromaDB SQLite 액세스 헬퍼
│   ├── rag_pipeline.py         # RAG 파이프라인 로직
│   ├── config.py               # 설정 관리
│   └── logging_config.py       # 로깅 설정
├── tests/                      # 테스트 파일
│   ├── conftest.py             # 테스트 픽스처
│   ├── test_api_*.py           # API 테스트
│   ├── test_rag_pipeline.py    # RAG 테스트
│   └── test_vector_stores.py   # 벡터 스토어 테스트
├── examples/                   # 사용 예제
│   ├── chromadb_sqlite_access.py  # ChromaDB SQLite 예제
│   ├── app_database_usage.py      # AppDatabase 예제
│   └── rag_with_database_logging.py  # RAG 데이터베이스 로깅 예제
├── docs/                       # 문서
│   ├── SQLITE_PERFORMANCE_ANALYSIS.md  # 성능 가이드
│   └── RAG_DATABASE_INTEGRATION.md     # RAG DB 통합 가이드
├── data/                       # 데이터 디렉토리
├── test_data/                  # 테스트 데이터 (자동 생성)
├── logs/                       # 애플리케이션 로그
├── chroma_db/                  # ChromaDB 저장소 (벡터)
│   └── chroma.sqlite3          # ChromaDB 내부 데이터베이스
├── sqlite/                     # 애플리케이션 데이터베이스
│   └── data.sqlite3            # 컨텍스트, 프롬프트, 세션, 로그
├── pyproject.toml              # 프로젝트 메타데이터
├── Makefile                    # 개발 명령어
├── requirements.txt            # 프로덕션 의존성
├── requirements-dev.txt        # 개발 의존성
├── .env.example                # 환경 템플릿
├── .pre-commit-config.yaml     # Pre-commit 훅
├── .ruff.toml                  # Ruff 설정
├── quick_test.sh               # 빠른 테스트 스크립트
├── test_all_features.sh        # 포괄적인 테스트 스크립트
├── verify_database_logging.py  # DB 로깅 검증 스크립트
├── TEST_GUIDE.md               # 테스트 가이드
├── MANUAL.md                   # 한국어 매뉴얼 (본 파일)
└── README.md                   # 영문 README
```

---

## 설정

### 환경 변수

모든 설정은 환경 변수를 통해 관리됩니다. 전체 목록은 `.env.example`을 참조하세요.

#### 주요 설정

```bash
# 애플리케이션
APP_NAME=RAG Vector Database API
DEBUG=False

# 서버
HOST=0.0.0.0
PORT=8000

# CORS (쉼표로 구분)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# LLM
LLM_PROVIDER=gemini  # gemini 또는 openai
LLM_MODEL=gemini-2.0-flash
LLM_TEMPERATURE=0.7

# 벡터 스토어
VECTOR_STORE_TYPE=chroma
CHROMA_PERSIST_DIRECTORY=./chroma_db

# RAG
DEFAULT_CHUNK_SIZE=1000
DEFAULT_CHUNK_OVERLAP=200
DEFAULT_K=4

# 임베딩
EMBEDDING_TYPE=huggingface
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# 로깅
LOG_LEVEL=INFO
LOG_FORMAT=json  # json 또는 text

# 데이터베이스
APP_DB_PATH=./sqlite/data.sqlite3
```

---

## 최근 개선사항

### 버전 1.0.0 (2025-10-05)

#### ✅ 보안 강화
- 설정 가능한 CORS (더 이상 모든 출처를 허용하지 않음)
- pydantic-settings를 사용한 중앙 집중식 설정
- 환경 기반 설정 관리

#### ✅ 테스팅 인프라
- 비동기 지원을 포함한 완전한 pytest 설정
- 8개의 포괄적인 테스트 파일
- 단위 및 통합 테스트 마커
- 커버리지 리포팅
- 전체 기능 테스트 스크립트
- 데이터베이스 검증 도구

#### ✅ 코드 품질 도구
- Black 코드 포맷터
- Ruff 린터
- MyPy 타입 검사기
- isort import 정렬기
- Pre-commit 훅

#### ✅ 로깅 시스템
- 구조화된 로깅 (JSON/텍스트 형식)
- 파일 및 콘솔 출력
- 설정 가능한 로그 레벨
- 요청 추적

#### ✅ 개발자 경험
- 공통 명령어가 포함된 Makefile
- 프로젝트 메타데이터를 위한 pyproject.toml
- 포괄적인 문서
- Pre-commit 훅

#### ✅ FastAPI 개선사항
- 더 이상 사용되지 않는 `@app.on_event` → 현대적인 `lifespan`으로 수정
- 더 나은 시작/종료 처리
- 개선된 오류 처리

#### ✅ 데이터베이스 아키텍처
- **이중 데이터베이스 시스템** - 벡터용 ChromaDB, 앱 데이터용 SQLite
- **AppDatabase 클래스** - 컨텍스트, 프롬프트 및 세션 관리
- **ChromaDBHelper 유틸리티** - ChromaDB의 SQLite에 안전한 액세스
- **성능 최적화** - 인덱싱된 쿼리, 효율적인 저장소
- **완전한 예제** - 즉시 사용 가능한 코드 샘플
- **데이터베이스 위치**: `./sqlite/data.sqlite3`
- **자동 로깅** - 모든 RAG 상호작용 추적
- **세션 추적** - 대화 컨텍스트 영속성

#### ✅ 새로운 기능
- 세션 및 컨텍스트 추적
- 통계를 포함한 프롬프트/응답 로깅
- 쿼리 히스토리 및 분석
- 데이터베이스 백업 유틸리티
- SQLite 성능 분석 문서
- 포괄적인 테스트 도구

### 영향 요약

- **유지보수성**: ⬆️ 크게 개선됨
- **코드 품질**: ⬆️ 전문적인 표준 적용
- **보안**: ⬆️ 프로덕션 준비 설정
- **테스팅**: ⬆️ 포괄적인 테스트 커버리지
- **개발자 온보딩**: ⬆️ 명확한 문서
- **데이터 관리**: ⬆️ 최적 성능을 위한 이중 데이터베이스 아키텍처
- **분석**: ⬆️ 내장 추적 및 통계

---

## 문제 해결

### 일반적인 문제

1. **Import 오류**
   - 가상 환경이 활성화되었는지 확인
   - 의존성 재설치: `pip install -r requirements.txt`

2. **API 키 오류**
   - `.env` 파일이 존재하고 유효한 키를 포함하는지 확인
   - 환경 변수가 로드되었는지 확인

3. **ChromaDB 오류**
   - `./chroma_db/` 디렉토리 삭제 후 재시작
   - 디스크 공간 및 권한 확인

4. **포트가 이미 사용 중**
   - `.env` 파일에서 PORT 변경
   - 포트 8000을 사용하는 프로세스 종료: `lsof -ti:8000 | xargs kill -9`

5. **데이터베이스 테이블이 없음**
   - 서버를 한 번 실행하여 데이터베이스 초기화
   - `python3 verify_database_logging.py`로 확인

### 도움 받기

- 문서 파일 확인
- `http://localhost:8000/docs`에서 대화형 문서 방문
- GitHub에서 이슈 열기

---

## 기여

기여를 환영합니다! 자세한 내용은 [CONTRIBUTING.md](CONTRIBUTING.md)를 참조하세요:

- 개발 설정
- 코드 스타일 가이드라인
- 테스팅 요구사항
- Pull request 프로세스
- 커밋 메시지 형식

### 빠른 기여 가이드

```bash
# 저장소를 포크하고 클론
git clone <your-fork-url>
cd rag_vectordb_project

# 개발 의존성 설치
pip install -e ".[dev]"
pre-commit install

# 기능 브랜치 생성
git checkout -b feature/your-feature

# 변경사항 작성 및 테스트
make format
make lint
make test

# 커밋 및 푸시
git commit -m "feat: 기능 설명"
git push origin feature/your-feature
```

---

## 로드맵

### 높은 우선순위
- [ ] CI/CD 파이프라인 추가 (GitHub Actions)
- [ ] 속도 제한 구현
- [ ] 캐싱 레이어 추가 (Redis)
- [ ] Docker 컨테이너화

### 중간 우선순위
- [ ] API 버전 관리
- [ ] 페이지네이션 지원
- [ ] Prometheus 메트릭
- [ ] 헬스 체크 세부사항

### 낮은 우선순위
- [ ] GraphQL 지원
- [ ] 웹훅
- [ ] 배치 작업
- [ ] 관리자 대시보드

---

## 라이선스

MIT 라이선스 - 자세한 내용은 LICENSE 파일을 참조하세요

---

## 감사의 말

다음 도구들로 구축되었습니다:
- [FastAPI](https://fastapi.tiangolo.com/) - 현대적인 웹 프레임워크
- [LangChain](https://langchain.com/) - LLM 애플리케이션 프레임워크
- [ChromaDB](https://www.trychroma.com/) - 벡터 데이터베이스
- [Google Gemini](https://ai.google.dev/) - LLM 제공자

---

## 연락처

질문, 이슈 또는 기여에 대해서는:
- GitHub Issues: <repository-url>/issues
- 문서: 이 저장소의 docs 참조

---

**즐거운 코딩 되세요! 🚀**
