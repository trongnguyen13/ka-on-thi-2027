#!/bin/bash
# KA 2027. macOS system Bash 3.2, per-user installation. No sudo or login items.
set -euo pipefail
export PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C
unset UNZIP UNZIPOPT ZIPINFO ZIPINFOOPT
umask 077
names=(ka-assistant ka-van ka-anh ka-su ka-dia ka-cand ka-planner)
repo=trongnguyen13/ka-on-thi-2027
base="$HOME/Library/Application Support/KA-On-Thi-2027"
current="$base/current"
skills="$HOME/.agents/skills"
app="$base/KA On thi 2027.app"
shortcut="$HOME/Desktop/KA On thi 2027.app"
source_file="${BASH_SOURCE[0]}"
die() { printf 'KA: %s\n' "$*" >&2; exit 1; }
exists() { [[ -e "$1" || -L "$1" ]]; }
check_path() {
    local p=$1
    while [[ "$p" != / && "$p" != . ]]; do
        [[ ! -L "$p" ]] || die "Không ghi qua liên kết: $p"
        p=$(dirname "$p")
    done
}
valid_tag() { [[ $1 =~ ^v(0|[1-9][0-9]{0,4})\.(0|[1-9][0-9]{0,4})\.(0|[1-9][0-9]{0,4})$ ]]; }
version() { local IFS=.; printf '%05d%05d%05d' ${1#v}; }
download() {
    curl -q -fsSL --max-redirs 4 --proto '=https' --proto-redir '=https' \
        --connect-timeout 5 --max-time 25 --max-filesize "$3" -A KA-On-Thi-2027 -o "$2" "$1"
    [[ $(wc -c < "$2") -le $3 ]]
}
metadata() {
    /usr/bin/osascript -l JavaScript - "$1" <<'JXA'
ObjC.import('Foundation')
function run(argv) {
    const data = $.NSData.dataWithContentsOfFile(argv[0])
    const r = JSON.parse(ObjC.unwrap($.NSString.alloc.initWithDataEncoding(data, $.NSUTF8StringEncoding)))
    if (r.draft !== false || r.prerelease !== false || !/^v\d+\.\d+\.\d+$/.test(r.tag_name)) throw Error("Invalid release")
    const a = r.assets.filter(x => x.name === "KA-2027.zip" && x.state === "uploaded")
    if (a.length !== 1 || !/^sha256:[a-f0-9]{64}$/.test(a[0].digest)) throw Error("Missing KA-2027.zip digest")
    return r.tag_name + " " + a[0].digest.slice(7)
}
JXA
}
unpack() {
    local zip="$1" dest="$2" name
    [[ $(shasum -a 256 < "$zip" | awk '{print $1}') == "$3" ]] || die "SHA-256 không khớp."
    unzip -Z -1 "$zip" > "$temp/paths"
    # Limit inputs before extraction. Reject links, case collisions and unexpected code.
    awk '
        NR>599 || length>151 || seen[tolower($0)]++ {exit 1}
        /^(README.md|BAT-DAU.md|Kiem-tra.html|Hoc-va-tu-kiem.html|KA.py|Mo-KA.cmd|Doi-chieu-nguon.csv|Ngan-hang.md|Theo-doi-trang.csv)$/ && /^[a-zA-Z0-9-]+\.[a-z]+$/ {next}
        /^ChatGPT\/(Chua\/)?([a-zA-Z0-9_-]+\.txt)?$/ {next}
        /^\.agents\/(skills\/)?$/ {next}
        /^\.agents\/skills\/ka-(assistant|van|anh|su|dia|cand|planner)\/(SKILL\.md|agents\/(openai\.yaml)?|references\/([a-zA-Z0-9_-]+\.md)?|scripts\/(doc_(van|su|dia)\.py)?)?$/ {next}
        {exit 1}
    ' "$temp/paths" || die "Đường dẫn lạ trong gói KA."
    unzip -Z -l "$zip" | awk '
        NR<=2 {next}
        /^[0-9]+ files?,/ {next}
        !/^[-d]/ || $4 !~ /^[0-9]+$/ || $4>12000000 || (size+=$4)>40000000 {exit 1}
        {count++}
        END {if(count!=expected)exit 1}
    ' expected="$(wc -l < "$temp/paths")" || die "Kiểu hoặc dung lượng tệp không hợp lệ."
    mkdir "$dest"
    unzip -qq "$zip" -d "$dest"
    [[ -z $(find "$dest" -type l -print) ]] || die "Gói có liên kết."
    for name in README.md BAT-DAU.md Kiem-tra.html Hoc-va-tu-kiem.html KA.py Mo-KA.cmd Doi-chieu-nguon.csv Ngan-hang.md Theo-doi-trang.csv ChatGPT/Gia-su-2027.txt; do
        [[ -s "$dest/$name" ]] || die "Thiếu $name"
    done
    for name in "${names[@]}"; do
        grep -Eq "^name: $name[[:space:]]*$" "$dest/.agents/skills/$name/SKILL.md" || die "Thiếu skill $name"
    done
}
# A single snapshot covers the lessons, version marker and all staged Codex copies.
manifest() (
    cd "$1"
    find . ! -type f ! -type d -print > "$temp/special"
    [[ ! -s "$temp/special" ]] || die "Thư mục KA chứa liên kết hoặc tệp đặc biệt."
    find . -type f ! -name .DS_Store ! -path './manifest' -print0 | xargs -0 shasum -a 256 | sort
)
state() {
    tag='' scope=user
    if exists "$current"; then
        check_path "$current"
        [[ -f "$current/installed.txt" && ! -L "$current/installed.txt" ]] || die "Thiếu phiên bản KA."
        tag=$(sed -n '1p' "$current/installed.txt")
        scope=$(sed -n '2p' "$current/installed.txt")
        valid_tag "$tag" && [[ "$scope" == user || "$scope" == project ]] || die "Không đọc được phiên bản KA."
    else
        local name
        for name in "${names[@]}"; do
            if exists "$skills/$name" || exists "$HOME/.codex/skills/$name"; then scope=project; fi
        done
        if [[ -L "$HOME/.agents" || -L "$skills" ]]; then scope=project; fi
    fi
}
verify() {
    local name path
    [[ -n "$tag" && -f "$current/manifest" && ! -L "$current/manifest" ]] || die "Chưa có bản KA đầy đủ."
    manifest "$current" > "$temp/check"
    cmp -s "$current/manifest" "$temp/check" || die "Tệp trong thư mục KA đã thay đổi. Giữ nguyên để em kiểm tra."
    for name in "${names[@]}"; do
        if [[ "$scope" == user ]]; then
            path="$skills/$name"
            check_path "$path"
            [[ -d "$path" && -z $(find "$path" ! -type f ! -type d -print) ]] || die "Kiểm tra lại $path"
            diff -qr -x .DS_Store "$current/KA/Codex/$name" "$path" >/dev/null || die "Giữ nguyên skill đã sửa: $path"
        else
            path="$current/KA/.agents/skills/$name"
        fi
        [[ -s "$path/SKILL.md" ]] || die "Thiếu $name"
    done
    [[ -s "$current/KA/Kiem-tra.html" && -s "$current/KA/Hoc-va-tu-kiem.html" ]] || die "Thiếu trang học."
}
# Keep the launcher outside the update payload. Its only entry points are local files.
make_app() {
    osacompile -o "$1" <<'APPLESCRIPT'
on run
    set rootFolder to (POSIX path of (path to home folder)) & "Library/Application Support/KA-On-Thi-2027/"
    set kaFolder to rootFolder & "current/KA/"
    try
        set statusText to do shell script "/bin/bash " & quoted form of (rootFolder & "launcher.sh") & " --update"
    on error errText
        set statusText to "Chưa cập nhật. Em vẫn có thể dùng bản đã cài." & return & errText
    end try
    set choice to button returned of (display dialog statusText with title "KA Ôn thi 2027" buttons {"Mở thư mục KA", "Ôn theo bài", "Làm đề kiểm tra"} default button 2)
    if choice is "Ôn theo bài" then set kaFolder to kaFolder & "Hoc-va-tu-kiem.html"
    if choice is "Làm đề kiểm tra" then set kaFolder to kaFolder & "Kiem-tra.html"
    do shell script "/usr/bin/open " & quoted form of kaFolder
end run
APPLESCRIPT
}
# Record the intended moves before each rename, so an interrupted write can be undone.
count=0
committed=no
swap() {
    count=$((count+1))
    dests[$count]="$2"
    origins[$count]="$1"
    if exists "$2"; then mv "$2" "$temp/prior.$count"; fi
    mv "$1" "$2"
}
finish() {
    local rc=$? i dst from keep=no
    trap - EXIT INT TERM HUP
    set +e
    if [[ "$committed" != yes ]]; then
        for ((i=count; i>0; i--)); do
            dst=${dests[$i]}
            from=${origins[$i]}
            if ! exists "$from" && exists "$dst"; then mv "$dst" "$temp/rejected.$i" || keep=yes; fi
            if exists "$temp/prior.$i"; then
                if exists "$dst"; then keep=yes; else mv "$temp/prior.$i" "$dst" || keep=yes; fi
            fi
        done
    fi
    if [[ $keep == no && "$temp" == "$base"/.work.* ]]; then
        rm -rf "$temp"
    else
        echo "KA giữ bản sao tại $temp" >&2
    fi
    rmdir "$base/.busy"
    exit "$rc"
}
prepare() {
    [[ $(uname -s) == Darwin && "$HOME" == /* && $EUID -ne 0 ]] || die "Hãy chạy bằng tài khoản học sinh trên macOS."
    check_path "$base"
    mkdir -p "$base"
    mkdir "$base/.busy" 2>/dev/null || die "KA đang cập nhật hoặc lần trước bị ngắt. Kiểm tra $base/.busy"
    temp=$(mktemp -d "$base/.work.XXXXXXXX") || { rmdir "$base/.busy"; exit 1; }
    trap finish EXIT
    trap 'exit 1' HUP INT TERM
    state
}
install_bundle() {
    local next=$1 digest=$2 zip=$3 name
    valid_tag "$next" || die "Phiên bản không hợp lệ."
    if [[ -n "$tag" ]]; then
        if [[ $(version "$next") < $(version "$tag") || "$tag" == "$next" ]]; then return; fi
        verify
    fi
    mkdir "$temp/new"
    unpack "$zip" "$temp/new/KA" "$digest"
    if [[ "$scope" == user ]]; then
        check_path "$skills"
        mkdir -p "$skills"
        mv "$temp/new/KA/.agents/skills" "$temp/new/KA/Codex"
        rmdir "$temp/new/KA/.agents"
        for name in README.md BAT-DAU.md; do
            sed -i '' 's|](\.agents/skills/|](Codex/|g' "$temp/new/KA/$name"
        done
        for name in "${names[@]}"; do
            if [[ -z "$tag" ]] && exists "$skills/$name"; then die "Đã có $name"; fi
            cp -R "$temp/new/KA/Codex/$name" "$temp/$name"
        done
    fi
    printf '%s\n%s\n' "$next" "$scope" > "$temp/new/installed.txt"
    manifest "$temp/new" > "$temp/new/manifest"
    if [[ "$scope" == user ]]; then
        for name in "${names[@]}"; do swap "$temp/$name" "$skills/$name"; done
    fi
    swap "$temp/new" "$current"
    state
    verify
}
setup_launcher() {
    check_path "$app"
    check_path "$base/launcher.sh"
    if ! exists "$base/launcher.sh"; then
        cp "$source_file" "$temp/launcher.sh"
        swap "$temp/launcher.sh" "$base/launcher.sh"
    fi
    if ! exists "$app"; then
        make_app "$temp/KA.app"
        swap "$temp/KA.app" "$app"
    fi
    if ! exists "$shortcut"; then
        mkdir -p "$HOME/Desktop"
        ln -s "$app" "$shortcut"
    fi
}
check_launcher() {
    [[ -x "$app/Contents/MacOS/applet" && -s "$base/launcher.sh" ]] || die "Thiếu trình khởi động."
    [[ -L "$shortcut" && $(readlink "$shortcut") == "$app" ]] || die "Kiểm tra lối tắt $shortcut"
}
main() {
    local action=${1:---install} next digest meta
    case "$action" in --install|--update|--verify) ;; *) exit 2 ;; esac
    prepare
    if [[ "$action" != --install && -z "$tag" ]]; then die "Chưa cài KA."; fi
    if [[ "$action" == --install ]]; then
        if exists "$shortcut" && [[ ! -L "$shortcut" || $(readlink "$shortcut") != "$app" ]]; then die "Đã có tệp khác tại $shortcut"; fi
        if [[ -z "$tag" ]] && { exists "$base/launcher.sh" || exists "$app"; }; then die "Đã có tệp khác tại $base"; fi
    fi
    if [[ "$action" != --verify ]]; then
        download "https://api.github.com/repos/$repo/releases/latest" "$temp/latest.json" 1000000
        meta=$(metadata "$temp/latest.json")
        read -r next digest <<< "$meta"
        valid_tag "$next" && [[ $digest =~ ^[a-f0-9]{64}$ ]] || die "Bản phát hành không hợp lệ."
        if [[ -z "$tag" || $(version "$next") > $(version "$tag") ]]; then
            download "https://github.com/$repo/releases/download/$next/KA-2027.zip" "$temp/package.zip" 16000000
            install_bundle "$next" "$digest" "$temp/package.zip"
        fi
    fi
    if [[ "$action" != --update ]]; then
        verify
        if [[ "$action" == --install ]]; then setup_launcher; fi
        check_launcher
    fi
    committed=yes
    if [[ "$scope" == project ]]; then
        echo "KA $tag · 7 skill. Đã có tên trùng, mở thư mục KA làm dự án trong Codex."
    else
        echo "KA $tag · 7 skill. Mở lại Codex và gõ \$ka-assistant."
    fi
    if [[ "$action" != --update ]]; then printf '%s\n%s\n' "$shortcut" "$current/KA"; fi
}
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then main "$@"; fi
