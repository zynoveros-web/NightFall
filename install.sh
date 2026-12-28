#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
RESET='\033[0m'

echo -e "${RED}NIGHTFALL 3.1${RESET} — Termux installer"
if [[ -z "${PREFIX:-}" || "${PREFIX}" != *com.termux* ]]; then
  echo "This installer is intended for Termux on Android."
  exit 1
fi

pkg update -y
pkg install -y python

ROOT="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
mkdir -p "$BIN"

cat > "$BIN/nightfall" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
cd "$ROOT"
exec python -m nightfall.cli "\$@"
EOF
chmod +x "$BIN/nightfall"

PROFILE="$HOME/.bashrc"
touch "$PROFILE"
if ! grep -q 'HOME/.local/bin' "$PROFILE"; then
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$PROFILE"
fi

python -m py_compile "$ROOT"/nightfall.py "$ROOT"/nightfall/*.py
echo -e "${GREEN}NIGHTFALL 3.1 installed.${RESET}"
echo "Restart Termux or run: source ~/.bashrc"
echo "Then run: nightfall"
echo "No Docker, root, API key, or pip packages are required."
