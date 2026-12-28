#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
RESET='\033[0m'

echo -e "${RED}NIGHTFALL${RESET} — Termux installer"

if [[ -z "${PREFIX:-}" || "${PREFIX}" != *com.termux* ]]; then
  echo "This installer is intended for Termux on Android."
  exit 1
fi

pkg update -y
pkg install -y python iproute2

ROOT="$(cd "$(dirname "$0")" && pwd)"
BIN="$HOME/.local/bin"
mkdir -p "$BIN"

cat > "$BIN/nightfall" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
exec python "$ROOT/nightfall.py" "\$@"
EOF
chmod +x "$BIN/nightfall"

PROFILE="$HOME/.bashrc"
touch "$PROFILE"
if ! grep -q 'HOME/.local/bin' "$PROFILE"; then
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$PROFILE"
fi

echo -e "${GREEN}NIGHTFALL installed successfully.${RESET}"
echo "Restart Termux or run: source ~/.bashrc"
echo "Launch with: nightfall"
echo "Optional Bluetooth: install the Termux:API Android app, then run pkg install termux-api"
