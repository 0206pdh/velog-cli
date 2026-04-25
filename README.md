# PDF to Velog Auto Draft Pipeline

공부 자료 PDF를 입력하면 벨로그용 기술 블로그 초안을 자동 생성하는 CLI 도구.

---

## 개요

PDF 파일을 분석해 텍스트를 추출하고, GPT-4o로 벨로그 스타일 Markdown 초안을 생성한다.
생성된 초안은 로컬에 저장되고, Velog에 바로 draft 또는 publish할 수 있다.

```text
PDF 입력
  ↓
문서 유형 판별 (텍스트형 / 이미지형 / 혼합형)
  ├─ 텍스트형 PDF → 텍스트 추출 → LLM 요약/재구성
  └─ 이미지형 PDF → 페이지 렌더링 → OCR/Vision 분석 → LLM 요약/재구성 (Phase 2)
  ↓
Velog용 Markdown 생성
  ↓
로컬 초안 저장 (~/.velog/output/)
  ↓
Velog draft 생성 또는 publish
```

---

## 설치

```bash
git clone https://github.com/0206pdh/velog-cli.git
cd velog-cli
bash install.sh
source ~/.bashrc
```

```powershell
git clone https://github.com/0206pdh/velog-cli.git
cd velog-cli
.\install.ps1
.\.venv\Scripts\velog.exe --help
```

Windows에서 `.venv\Scripts` 아래에 `python.exe`, `pythonw.exe`만 있고 `pip.exe`, `velog.exe`가 없다면 가상환경이 비정상 생성된 상태다. 아래처럼 다시 만든 뒤 설치한다.

```powershell
Remove-Item -Recurse -Force .venv
python -m venv .venv
.\install.ps1
```

설치 후 `~/.velog/.env` 파일에 API 키를 입력한다.

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
VELOG_ACCESS_TOKEN=         # velog.io 쿠키의 access_token 값
VELOG_USERNAME=             # velog 아이디
```

### VELOG_ACCESS_TOKEN 확인 방법

1. [velog.io](https://velog.io) 로그인
2. 브라우저 개발자도구 → Application → Cookies → `access_token` 값 복사

---

## 사용법

```bash
# draft 생성 (기본값 — 검토 후 수동 발행)
velog path/to/document.pdf

# 즉시 발행
velog path/to/document.pdf --publish

# 공백/한글/괄호가 포함된 경로는 따옴표로 감싸기
velog "C:\Users\...\강의자료\1. 네트워크 기본.pdf" --publish
```

출력 예시:

```
  PDF loaded: 1. 네트워크 기본 및 패킷트레이서 사용법.pdf
  document_type=hybrid | pages=46 | avg_chars=217 | text_pages=13 | image_pages=14
  Extracting text...
  Split into 1 chunk(s)
  Generating Velog post draft...
  markdown saved: ~/.velog/output/OSI_계층부터_서브넷팅ARP까지_핵심_정리.md
  velog published: osi-계층부터-서브넷팅arp까지-핵심-정리

Done! Output: ~/.velog/output/OSI_계층부터_서브넷팅ARP까지_핵심_정리.md
```

---

## 파일 저장 위치

| 경로 | 내용 |
|---|---|
| `~/.velog/.env` | API 키 및 설정 |
| `~/.velog/output/` | 생성된 Markdown 초안 |
| `~/.velog/logs/` | 실행 로그 (Phase 4) |

---

## 프로젝트 구조

```
velog-cli/
├── app/
│   ├── main.py               # CLI 진입점 (Typer)
│   ├── config.py             # 환경변수 로딩, 경로 설정
│   ├── pipeline.py           # 전체 파이프라인 오케스트레이션
│   ├── classifier.py         # PDF 유형 판별 (텍스트/이미지/혼합)
│   ├── pdf_text_reader.py    # 텍스트 추출, 정규화, chunking
│   ├── pdf_image_renderer.py # 페이지 PNG 렌더링 (Phase 2)
│   ├── ocr_engine.py         # OCR 처리 (Phase 2)
│   ├── vision_analyzer.py    # GPT-4o Vision 페이지 분석 (Phase 2)
│   ├── content_merger.py     # 청크/페이지 결과 병합
│   ├── summarizer.py         # LLM 요약 및 포스트 생성
│   ├── markdown_builder.py   # Jinja2 템플릿 렌더링 및 파일 저장
│   ├── velog_publisher.py    # Velog GraphQL API 연동
│   └── prompts.py            # LLM 프롬프트 정의
├── templates/
│   └── velog_post.md.j2      # Velog 포스트 Markdown 템플릿
├── tests/
│   ├── test_classifier.py
│   ├── test_pdf_text_reader.py
│   ├── test_markdown_builder.py
│   └── test_content_merger.py
├── install.sh
├── pyproject.toml
└── requirements.txt
```

---

## 구현 현황

| Phase | 내용 | 상태 |
|---|---|---|
| Phase 1 | 텍스트형 PDF MVP (CLI + 텍스트 추출 + GPT 요약 + Velog 발행) | ✅ 완료 |
| Phase 2 | 이미지형 PDF 대응 (페이지 렌더링 + OCR + Vision 분석) | 🔲 예정 |
| Phase 3 | Hybrid 안정화 (페이지별 분기 처리) | 🔲 예정 |
| Phase 4 | 운영성 강화 (로그, 재시도, 폴더 감시, 웹 업로드) | 🔲 예정 |

---

## 기술 스택

- **Python 3.11+**
- **PyMuPDF** — PDF 텍스트 추출 및 페이지 렌더링
- **OpenAI API (gpt-4o)** — 요약 및 블로그 포스트 생성
- **Jinja2** — Markdown 템플릿 렌더링
- **Typer + Rich** — CLI 인터페이스
- **Velog GraphQL API** — draft 생성 및 발행

---

## 테스트

```bash
pip install pytest
pytest tests/ -v
```

---

## 주의사항

- `OPENAI_API_KEY` 미설정 시 GPT 요약 단계에서 에러 발생
- `VELOG_ACCESS_TOKEN` 미설정 시 Markdown은 로컬 저장되고 Velog 업로드는 건너뜀
- 이미지형 PDF는 Phase 2 구현 전까지 텍스트 추출 fallback으로 처리됨 (결과 품질 낮을 수 있음)
- Velog access token은 만료 기간이 있으므로 발행 실패 시 재발급 필요
