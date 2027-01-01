#!/bin/bash
# KA 2027. macOS system Bash 3.2, per-user installation. No sudo or login items.
set -euo pipefail
export PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C
unset UNZIP UNZIPOPT ZIPINFO ZIPINFOOPT
umask 077
names=(ka-assistant ka-van ka-anh ka-su ka-dia ka-cand ka-planner ka-toan)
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
    local timeout=35
    if [[ $3 -gt 16000000 ]]; then timeout=900; fi
    curl -q -fsSL --retry 2 --max-redirs 4 --proto '=https' --proto-redir '=https' \
        --connect-timeout 5 --max-time "$timeout" --max-filesize "$3" -A KA-On-Thi-2027 -o "$2" "$1"
    [[ $(wc -c < "$2") -le $3 ]]
}
metadata() {
    /usr/bin/osascript -l JavaScript - "$1" <<'JXA'
ObjC.import('Foundation')
function run(argv) {
    const data = $.NSData.dataWithContentsOfFile(argv[0])
    const r = JSON.parse(ObjC.unwrap($.NSString.alloc.initWithDataEncoding(data, $.NSUTF8StringEncoding)))
    if (r.draft !== false || r.prerelease !== false || !/^v\d+\.\d+\.\d+$/.test(r.tag_name)) throw Error("Invalid release")
    const a = r.assets.filter(x => x.name === "KA-2027-Codex.zip" && x.state === "uploaded")
    if (a.length !== 1 || !/^sha256:[a-f0-9]{64}$/.test(a[0].digest)) throw Error("Missing KA-2027-Codex.zip digest")
    const offline = r.assets.filter(x => x.name === "KA-2027-Offline.zip" && x.state === "uploaded")
    if (offline.length !== 1 || !/^sha256:[a-f0-9]{64}$/.test(offline[0].digest)) throw Error("Missing offline digest")
    return r.tag_name + " " + a[0].digest.slice(7) + " " + offline[0].digest.slice(7)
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
        /^\.agents\/skills\/ka-(assistant|van|anh|su|dia|cand|planner|toan)\/(SKILL\.md|agents\/(openai\.yaml)?|references\/([a-zA-Z0-9_-]+\.md)?|scripts\/(doc_(van|su|dia)\.py)?)?$/ {next}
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
    for name in agents/openai.yaml references/chua.md references/kho-kien-thuc.md; do
        [[ -s "$dest/.agents/skills/ka-toan/$name" ]] || die "Thiếu ka-toan/$name"
    done
    for name in "${names[@]}"; do
        grep -Eq "^name: $name[[:space:]]*$" "$dest/.agents/skills/$name/SKILL.md" || die "Thiếu skill $name"
    done
}
# A legacy launcher may already have applied the same release tag with seven skills.
legacy_skills() {
    [[ -f "$current/manifest" ]] && ! grep -q '/ka-toan/SKILL.md$' "$current/manifest"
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
# Only paths in this strict index can be downloaded or carried into a new snapshot.
paper_index() {
    local file="$1/ChatGPT/De-goc.txt"
    [[ -s "$file" && ! -L "$file" ]] || die "Thiếu danh mục đề. Cần cài bản KA mới."
    awk '
        NR==1 {if(length!=40 || /[^0-9a-f]/) exit 1; next}
        NF!=2 || NR>5001 || length($1)!=64 || $1~/[^0-9a-f]/ || $0!=$1"  "$2 || seen[$2]++ {exit 1}
        $2!~/^De-(Toan\/M[0-9][0-9][0-9]B?|(Van\/V|Anh\/A|Su\/S|Dia\/D)[0-9][0-9][0-9])\.js$/ {exit 1}
        {split($2,a,"/"); folders[a[1]]=1; print}
        END {for (k in folders) n++; if(n!=5) exit 1}
    ' "$file" > "$temp/expected" || die "Danh mục đề không hợp lệ."
    revision=$(head -1 "$file")
    paper_count=$(wc -l < "$temp/expected" | tr -d ' ')
}
# The ordinary snapshot manifest also protects the paper index. Permit repairs
# only for files named by that index. Keep local changes outside the student tree.
paper_state() {
    local root=$1
    awk '$2 ~ /^\.\/KA\/De-/ {sub(/^\.\/KA\//,"",$2);print $1"  "$2}' "$temp/check" > "$temp/have"
    if [[ -f "$root/ChatGPT/De-goc.txt" ]]; then
        paper_index "$root"
        awk 'NR==FNR {h[$2]=$1;next} !($2 in h) {exit 1} h[$2]!=$1 {print $2}' \
          "$temp/expected" "$temp/have" > "$temp/edited" || die "Thư mục đề có tệp riêng. Hãy giữ riêng trước khi cập nhật."
    else
        [[ ! -s "$temp/have" ]] || die "Thư mục đề có tệp riêng."
        : > "$temp/edited"
    fi
}
check_papers() {
    local root=$1
    paper_index "$root"
    (cd "$root" && shasum -a 256 -c "$temp/expected" > "$temp/checked") || die "Thiếu đề hoặc sai SHA-256."
}
sync_papers() {
    local root=$1 next=$2 name copydir
    paper_index "$root"
    : > "$temp/reuse"
    : > "$temp/need"
    if [[ ! -f "$temp/have" ]]; then : > "$temp/have"; fi
    awk -v keep="$temp/reuse" -v need="$temp/need" '
        FILENAME==ARGV[1] {h[$2]=$1; next}
        {if (h[$2]==$1) print $2 > keep; else print $2 > need}
    ' "$temp/have" "$temp/expected"
    if [[ -s "$temp/edited" ]]; then
        copydir=$(mktemp -d "$base/Paper-backup.XXXXXXXX")
        (cd "$current/KA" && tar -cf - -T "$temp/edited") | (cd "$copydir" && tar -xf -)
    fi
    downloaded=$(wc -l < "$temp/need" | tr -d ' ')
    if [[ ! -s "$temp/reuse" ]]; then
        download "https://github.com/$repo/releases/download/$next/KA-2027-Offline.zip" "$temp/offline.zip" 400000000
        [[ $(shasum -a 256 < "$temp/offline.zip" | awk '{print $1}') == "$offline_digest" ]] || die "Sai SHA-256 gói ngoại tuyến."
        unzip -Z -1 "$temp/offline.zip" | awk '/^De-.*\/.*\.js$/' | sort > "$temp/entries"
        sort "$temp/need" > "$temp/names"
        cmp -s "$temp/entries" "$temp/names" || die "Danh sách đề trong ZIP không khớp."
        unzip -Z -l "$temp/offline.zip" | awk '/ De-.*\/.*\.js$/ {if(!/^-/ || $4>12000000 || (size+=$4)>600000000) exit 1}' || die "Tệp đề không hợp lệ."
        unzip -qq "$temp/offline.zip" 'De-*/*.js' -d "$root"
    else
        (cd "$current/KA" && tar -cf - -T "$temp/reuse") | (cd "$root" && tar -xf -)
        while IFS= read -r name; do
            mkdir -p "$root/$(dirname "$name")"
            download "https://raw.githubusercontent.com/$repo/$revision/$name" "$root/$name" 12000000
        done < "$temp/need"
    fi
    [[ -z $(find "$root" ! -type f ! -type d -print) ]] || die "Tệp đề không hợp lệ."
    check_papers "$root"
}
verify() {
    local name path
    [[ -n "$tag" && -f "$current/manifest" && ! -L "$current/manifest" ]] || die "Chưa có bản KA đầy đủ."
    manifest "$current" > "$temp/check"
    if [[ ${1:-} == repair ]]; then
        # Refuse changes outside managed papers, including edits to the index.
        awk '$2 !~ /^\.\/KA\/De-/' "$current/manifest" > "$temp/a"
        awk '$2 !~ /^\.\/KA\/De-/' "$temp/check" > "$temp/b"
        cmp -s "$temp/a" "$temp/b" || die "Tệp trong thư mục KA đã thay đổi. Giữ nguyên để em kiểm tra."
        paper_state "$current/KA"
    else
        cmp -s "$current/manifest" "$temp/check" || die "Tệp trong thư mục KA đã thay đổi. Giữ nguyên để em kiểm tra."
        check_papers "$current/KA"
    fi
    for name in "${names[@]}"; do
        if [[ "$name" == ka-toan && ${1:-} == repair ]] && legacy_skills; then
            if [[ "$scope" == user ]] && { exists "$skills/ka-toan" || exists "$HOME/.codex/skills/ka-toan"; }; then
                die "Đã có ka-toan cài riêng. Hãy sao lưu và chuyển thư mục đó ra ngoài trước khi nâng KA."
            fi
            continue
        fi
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
        if [[ $(version "$next") < $(version "$tag") ]]; then return; fi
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
            if { [[ -z "$tag" ]] || { [[ "$name" == ka-toan ]] && legacy_skills; }; } && exists "$skills/$name"; then die "Đã có $name"; fi
            cp -R "$temp/new/KA/Codex/$name" "$temp/$name"
        done
    fi
    printf '%s\n%s\n' "$next" "$scope" > "$temp/new/installed.txt"
    sync_papers "$temp/new/KA" "$next"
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
    if ! exists "$base/launcher.sh" || ! cmp -s "$source_file" "$base/launcher.sh"; then
        if exists "$base/launcher.sh"; then
            saved_launcher=$(mktemp "$base/launcher.previous.XXXXXXXX")
            cp "$base/launcher.sh" "$saved_launcher"
        fi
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
    if [[ "$action" == --verify-papers || "$action" == --verify-skills ]]; then action=--verify; fi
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
        read -r next digest offline_digest <<< "$meta"
        if [[ -n "$tag" ]]; then verify repair; fi
        valid_tag "$next" && [[ $digest =~ ^[a-f0-9]{64}$ ]] || die "Bản phát hành không hợp lệ."
        if [[ -z "$tag" || $(version "$next") > $(version "$tag") ]] || { [[ "$next" == "$tag" ]] && legacy_skills; }; then
            download "https://github.com/$repo/releases/download/$next/KA-2027-Codex.zip" "$temp/package.zip" 16000000
            install_bundle "$next" "$digest" "$temp/package.zip"
        elif [[ -n "$tag" ]]; then
            paper_index "$current/KA"
            sort "$temp/have" > "$temp/actual"
            sort "$temp/expected" > "$temp/target"
            if ! cmp -s "$temp/actual" "$temp/target"; then
                [[ "$tag" == "$next" ]] || die "Không hạ cấp kho đề."
                mkdir "$temp/new"
                (cd "$current" && tar --exclude='./KA/De-*' -cf - .) | (cd "$temp/new" && tar -xf -)
                sync_papers "$temp/new/KA" "$tag"
                manifest "$temp/new" > "$temp/new/manifest"
                swap "$temp/new" "$current"
                verify
            fi
        fi
    fi
    if [[ "$action" != --update ]]; then
        verify
        if [[ "$action" == --install ]]; then setup_launcher; fi
        check_launcher
    fi
    committed=yes
    echo "Đã xác minh $paper_count tệp đề của 5 môn. Tải ${downloaded:-0} tệp."
    if [[ "$scope" == project ]]; then
        echo "KA $tag · 8 skill. Đã có tên trùng, mở thư mục KA làm dự án trong Codex."
    else
        echo "KA $tag · 8 skill. Mở lại Codex và gõ \$ka-assistant."
    fi
    if [[ "$action" != --update ]]; then printf '%s\n%s\n' "$shortcut" "$current/KA"; fi
}
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then main "$@"; fi
