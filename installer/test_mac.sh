#!/bin/bash
# Native, isolated macOS tests. No real student profile, release or network required.
set -euo pipefail
cd "$(dirname "$0")/.."
sandbox=$(mktemp -d)
sandbox=$(cd "$sandbox" && pwd -P)
trap 'rm -rf "$sandbox"' EXIT
export HOME="$sandbox/Học sinh 12"
mkdir -p "$HOME/KA-2027/Bai-kiem-tra"
echo keep > "$HOME/KA-2027/Bai-kiem-tra/example"
git archive --format=zip -o "$sandbox/KA.zip" HEAD -- \
    .agents/skills/ka-{assistant,van,anh,su,dia,cand,planner} ChatGPT \
    README.md BAT-DAU.md Kiem-tra.html Hoc-va-tu-kiem.html KA.py Mo-KA.cmd \
    Doi-chieu-nguon.csv Ngan-hang.md Theo-doi-trang.csv
digest=$(shasum -a 256 < "$sandbox/KA.zip" | awk '{print $1}')
release() {
    printf '{"draft":false,"prerelease":false,"tag_name":"%s","assets":[{"state":"uploaded","name":"KA-2027.zip","digest":"sha256:%s"}]}' \
        "$1" "${2:-$digest}" > "$sandbox/latest.json"
}
# Only the test driver replaces network I/O. Each trial uses a fresh Bash process and exit trap.
trial() {
    /bin/bash -eu -c '
        source installer/Cai-KA.command
        download() {
            case "$1" in
                */releases/latest) cp "$sandbox/latest.json" "$2" ;;
                */KA-2027.zip) cp "$sandbox/KA.zip" "$2" ;;
                *) exit 42 ;;
            esac
        }
        if [[ -e "$sandbox/break" ]]; then
            mv() {
                if [[ $1 == "$temp/new" ]]; then return 99; fi
                command mv "$@"
            }
        fi
        main "$@"
    ' test "$@"
}
export sandbox
reject() {
    if trial "$@"; then echo "Unexpected success $*"; exit 1; fi
}
base="$HOME/Library/Application Support/KA-On-Thi-2027"
marker="$base/current/installed.txt"
release v2.4.0
trial --install
trial --install
/bin/bash installer/Cai-KA.command --verify
test "$(tail -1 "$marker")" = user
test -f "$HOME/.agents/skills/ka-assistant/SKILL.md"
test -L "$HOME/Desktop/KA On thi 2027.app"
osadecompile "$base/KA On thi 2027.app" | grep -q -- '--update'
echo 'PASS native app, shortcut, repeat installation and seven skills'
study="$base/current/KA"
cmp "$study/ChatGPT/KA-Desktop.txt" "$HOME/.agents/skills/ka-assistant/references/ka-desktop.md"
test -s "$study/ChatGPT/Bat-dau-KA.txt"
for page in Kiem-tra.html Hoc-va-tu-kiem.html; do
    grep -q 'id="kaIntro"' "$study/$page"
done
test "$(printf 'MacTest\n' | python3 -X utf8 -B "$study/KA.py" --progress TM)" = '{}'
echo 'PASS Desktop tutor, both pages and private progress CLI'
release v2.10.0
touch "$sandbox/break"
reject --update
rm "$sandbox/break"
trial --verify
test "$(head -1 "$marker")" = v2.4.0
trial --update
test "$(head -1 "$marker")" = v2.10.0
release v2.5.0
trial --update
test "$(head -1 "$marker")" = v2.10.0
test "$(cat "$HOME/KA-2027/Bai-kiem-tra/example")" = keep
echo 'PASS rollback, upgrade, no downgrade, history'
release v3.0.0 "$(printf '%064d' 0)"
reject --update
release v3.0.0-rc1
reject --update
rm "$sandbox/latest.json"
reject --update
trial --verify
echo 'PASS wrong digest, prerelease and offline retention'
release v3.0.0
echo custom >> "$HOME/.agents/skills/ka-anh/SKILL.md"
reject --update
test "$(tail -1 "$HOME/.agents/skills/ka-anh/SKILL.md")" = custom
export HOME="$sandbox/Other"
mkdir -p "$HOME/.codex/skills/ka-dia"
trial --install
test -s "$HOME/Library/Application Support/KA-On-Thi-2027/current/KA/.agents/skills/ka-dia/SKILL.md"
test ! -e "$HOME/.agents/skills/ka-dia"
echo 'PASS preserve edits and project fallback'
export HOME="$sandbox/Bad"
echo extra > "$sandbox/extra"
(cd "$sandbox" && zip -q KA.zip extra)
release v4.0.0 "$(shasum -a 256 < "$sandbox/KA.zip" | awk '{print $1}')"
reject --install
test ! -e "$HOME/.agents/skills/ka-assistant"
echo 'PASS unexpected zip entry rejected'
