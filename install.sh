#!/usr/bin/env bash
# velog-cli 설치 스크립트
# ~/.velog venv에 설치하고 ~/.local/bin/velog 심볼릭 링크 생성
set -e

VELOG_HOME="$HOME/.velog"
VENV="$VELOG_HOME/venv"
BIN="$HOME/.local/bin"

echo "  Installing velog-cli to $VENV ..."

# venv 생성 (없으면)
if [ ! -d "$VENV" ]; then
    python3 -m venv "$VENV"
fi

# 패키지 설치
"$VENV/bin/pip" install --quiet --upgrade pip
"$VENV/bin/pip" install --quiet "$(dirname "$0")"

# ~/.local/bin 없으면 생성
mkdir -p "$BIN"

# 심볼릭 링크
ln -sf "$VENV/bin/velog" "$BIN/velog"

# .env 파일 초기화 (없을 때만)
ENV_FILE="$VELOG_HOME/.env"
if [ ! -f "$ENV_FILE" ]; then
    cat > "$ENV_FILE" << 'EOF'
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
VELOG_ACCESS_TOKEN=
VELOG_USERNAME=
EOF
    echo "  Created $ENV_FILE — fill in your API keys."
fi

# PATH 등록 (없을 때만)
for RC in "$HOME/.bashrc" "$HOME/.bash_profile" "$HOME/.zshrc"; do
    if [ -f "$RC" ] && ! grep -q '\.local/bin' "$RC"; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$RC"
    fi
done

echo ""
echo "  Done! Run: velog --help"
echo "  Config:    $ENV_FILE"
echo "  Output:    $VELOG_HOME/output/"
echo ""
echo "  If 'velog' command not found, run: source ~/.bashrc"
