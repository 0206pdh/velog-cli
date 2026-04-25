from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# ~/.velog/.env 고정 위치에서 로딩 (어디서 실행해도 동일하게 동작)
VELOG_HOME = Path.home() / ".velog"
_ENV_FILE = VELOG_HOME / ".env"
_LOCAL_ENV_FILE = Path(__file__).parent.parent / ".env"

if _ENV_FILE.exists():
    load_dotenv(dotenv_path=_ENV_FILE)
elif _LOCAL_ENV_FILE.exists():
    load_dotenv(dotenv_path=_LOCAL_ENV_FILE)

OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")

VELOG_ACCESS_TOKEN: str = os.getenv("VELOG_ACCESS_TOKEN", "")
VELOG_USERNAME: str = os.getenv("VELOG_USERNAME", "")

# chunk 크기 (문자 수 기준)
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "12000"))

# 텍스트형/이미지형 판별 임계값
TEXT_PAGE_THRESHOLD: int = 300   # 평균 글자 수 이상 → 텍스트형
IMAGE_PAGE_THRESHOLD: int = 50   # 평균 글자 수 이하 → 이미지형

# 출력 디렉토리: ~/.velog/output/
OUTPUT_DIR = VELOG_HOME / "output"
LOGS_DIR = VELOG_HOME / "logs"

# 템플릿은 패키지 내부에 고정
TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

VELOG_HOME.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
