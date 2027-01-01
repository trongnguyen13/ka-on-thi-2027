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
    .agents/skills/ka-{assistant,van,anh,su,dia,cand,planner,toan} ChatGPT \
    README.md BAT-DAU.md Kiem-tra.html Hoc-va-tu-kiem.html KA.py Mo-KA.cmd \
    Doi-chieu-nguon.csv Ngan-hang.md Theo-doi-trang.csv
digest=$(shasum -a 256 < "$sandbox/KA.zip" | awk '{print $1}')
git archive --format=zip -o "$sandbox/offline.zip" HEAD -- De-{Toan,Van,Anh,Su,Dia}
offline_digest=$(shasum -a 256 < "$sandbox/offline.zip" | awk '{print $1}')
release() {
    printf '{"draft":false,"prerelease":false,"tag_name":"%s","assets":[{"state":"uploaded","name":"KA-2027-Codex.zip","digest":"sha256:%s"},{"state":"uploaded","name":"KA-2027-Offline.zip","digest":"sha256:%s"}]}' \
        "$1" "${2:-$digest}" "$offline_digest" > "$sandbox/latest.json"
}
# Only the test driver replaces network I/O. Each trial uses a fresh Bash process and exit trap.
trial() {
    /bin/bash -eu -c '
        source installer/Cai-KA.command
        download() {
            case "$1" in
                */releases/latest) cp "$sandbox/latest.json" "$2" ;;
                */KA-2027-Codex.zip) cp "$sandbox/KA.zip" "$2" ;;
                */KA-2027-Offline.zip) echo full >> "$sandbox/traffic"; cp "$sandbox/offline.zip" "$2" ;;
                */De-Anh/A001.js)
                    echo A001 >> "$sandbox/traffic"
                    if [[ -f "$sandbox/bad" ]]; then echo invalid > "$2"
                    elif [[ -f "$sandbox/edit" ]]; then cp "$sandbox/edit" "$2"
                    else cp De-Anh/A001.js "$2"; fi ;;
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
for name in ka-{assistant,van,anh,su,dia,cand,planner,toan}; do
    test -s "$HOME/.agents/skills/$name/SKILL.md"
    diff -qr ".agents/skills/$name" "$HOME/.agents/skills/$name"
done
trial --verify-skills
test -L "$HOME/Desktop/KA On thi 2027.app"
osadecompile "$base/KA On thi 2027.app" | grep -q -- '--update'
echo 'PASS native app, shortcut, repeat installation and eight skills'
study="$base/current/KA"
test "$(cat "$sandbox/traffic")" = full
test "$(find "$study" -name '*.js' | wc -l)" -eq "$(awk 'END {print NR-1}' ChatGPT/De-goc.txt)"
echo custom > "$study/De-Anh/A001.js"
touch "$sandbox/bad"
reject --update
test "$(cat "$study/De-Anh/A001.js")" = custom
rm "$sandbox/bad"
trial --update
cmp De-Anh/A001.js "$study/De-Anh/A001.js"
test "$(cat "$base"/Paper-backup.*/De-Anh/A001.js | head -1)" = custom
rm "$study/De-Anh/A001.js"
trial --update
trial --verify
test "$(grep -c A001 "$sandbox/traffic")" = 3
test "$(grep -c full "$sandbox/traffic")" = 1
echo 'PASS cold, repeat, corrupt download, backup, repair and partial folders'
# A legacy launcher may already have installed the new core on its own.
mkdir "$sandbox/hold"
mv "$study"/De-{Anh,Dia,Su,Toan,Van} "$sandbox/hold/"
(cd "$base/current" && find . -type f ! -path ./manifest -print0 | xargs -0 shasum -a 256 | sort) > "$base/current/manifest"
echo '# prior launcher' >> "$base/launcher.sh"
trial --install
cmp installer/Cai-KA.command "$base/launcher.sh"
trial --verify-papers
test "$(grep -c full "$sandbox/traffic")" = 2
mv "$study/Codex/ka-toan" "$sandbox/hold/math"
mv "$HOME/.agents/skills/ka-toan" "$sandbox/hold/user-math"
(cd "$base/current" && find . -type f ! -path ./manifest -print0 | xargs -0 shasum -a 256 | sort) > "$base/current/manifest"
reject --verify-skills
mkdir -p "$HOME/.codex/skills/ka-toan"
reject --install
rmdir "$HOME/.codex/skills/ka-toan"
trial --install
trial --verify-skills
diff -qr .agents/skills/ka-toan "$HOME/.agents/skills/ka-toan"
test "$(grep -c full "$sandbox/traffic")" = 2
echo 'PASS migration from seven to eight skills without downloading papers again'
echo 'PASS same-tag migration from lightweight core and launcher replacement'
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
mkdir -p "$sandbox/delta/ChatGPT"
echo updated > "$sandbox/edit"
new_sha=$(shasum -a 256 < "$sandbox/edit" | awk '{print $1}')
awk -v hash="$new_sha" '$2=="De-Anh/A001.js" {$0=hash"  "$2} {print}' ChatGPT/De-goc.txt > "$sandbox/delta/ChatGPT/De-goc.txt"
cp "$sandbox/KA.zip" "$sandbox/original.zip"
(cd "$sandbox/delta" && zip -q "$sandbox/KA.zip" ChatGPT/De-goc.txt)
release v2.11.0 "$(shasum -a 256 < "$sandbox/KA.zip" | awk '{print $1}')"
trial --update
cmp "$sandbox/edit" "$study/De-Anh/A001.js"
test "$(grep -c A001 "$sandbox/traffic")" = 4
test "$(grep -c full "$sandbox/traffic")" = 2
mv "$sandbox/original.zip" "$sandbox/KA.zip"
rm "$sandbox/edit"
echo 'PASS one changed paper across versions'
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
mkdir -p "$HOME/.codex/skills/ka-toan"
trial --install
test -s "$HOME/Library/Application Support/KA-On-Thi-2027/current/KA/.agents/skills/ka-toan/SKILL.md"
test ! -e "$HOME/.agents/skills/ka-toan"
echo 'PASS preserve edits and project fallback'
export HOME="$sandbox/Missing"
cp "$sandbox/KA.zip" "$sandbox/backup.zip"
zip -qd "$sandbox/KA.zip" .agents/skills/ka-toan/references/chua.md
release v4.0.0 "$(shasum -a 256 < "$sandbox/KA.zip" | awk '{print $1}')"
reject --install
test ! -e "$HOME/.agents/skills/ka-toan"
mv "$sandbox/backup.zip" "$sandbox/KA.zip"
export HOME="$sandbox/Bad"
echo extra > "$sandbox/extra"
(cd "$sandbox" && zip -q KA.zip extra)
release v4.0.0 "$(shasum -a 256 < "$sandbox/KA.zip" | awk '{print $1}')"
reject --install
test ! -e "$HOME/.agents/skills/ka-assistant"
echo 'PASS unexpected zip entry rejected'
