"""Tra tệp theo mã KA, chỉ đọc học liệu từ thư mục đã chọn."""
import argparse
from pathlib import Path
import re
import sys
import unicodedata

def lookup():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ma", type=str.upper)
    parser.add_argument("--thu-muc", type=Path, default=Path("TaiLieu") / "Lich Su")
    parser.add_argument("--chua", action="store_true", help="Đọc cả phần đáp án khi chữa")
    args = parser.parse_args()
    index = Path(__file__).resolve().parents[1] / "references" / "kho-su.md"
    rows = [line.split(" | ") for line in index.read_text(encoding="utf-8-sig").splitlines()
            if line.startswith("| " + args.ma + " | ")]
    if len(rows) != 1 or not args.thu_muc.is_dir():
        sys.exit("Kiểm tra mã KA và đường dẫn thư mục môn học.")
    found = [p for p in args.thu_muc.iterdir() if p.is_file()
             and unicodedata.normalize("NFC", p.name) == rows[0][1]]
    if len(found) != 1:
        sys.exit("Cần tìm đúng tệp " + rows[0][1])
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    return args, found[0], rows[0]

def main():
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    args, path, row = lookup()
    if path.suffix.lower() != ".docx":
        sys.exit("Đây là DOC cũ. Đọc trực tiếp hoặc xin ảnh phần em cần.")
    with ZipFile(path) as z:
        body = ET.fromstring(z.read("word/document.xml")).find("{*}body")
    print(args.ma, path.name)
    def paragraph(p):
        return "".join(t.text or "" for t in p.findall(".//{*}t"))
    for el in body:
        if el.tag.endswith("}p"):
            block = paragraph(el)
        elif el.tag.endswith("}tbl"):
            block = "\n".join(" | ".join(" ".join(paragraph(p) for p in cell.findall(".//{*}p"))
                                      for cell in tr.findall("{*}tc")) for tr in el.findall("{*}tr"))
        else:
            continue
        block = unicodedata.normalize("NFC", block).strip()
        if not args.chua:
            if re.search(r"(?i)(?:\b\d{1,2}\s*[-.:]\s*[A-D](?:/[A-D])?[\s|]*){3,}|\bĐáp án\s*\||\bLệnh hỏi\s*\|", block):
                return
            end = re.search(r"(?im)^\s*(?:[-–—*.\s]*HẾT\b|(?:[IVX]+\.\s*)?(?:ĐÁP ÁN|HƯỚNG DẪN (?:CHẤM|GIẢI)|LỜI GIẢI)\b)",block)
            if end:
                print(block[:end.start()])
                return
        if block:
            print(block)

if __name__ == "__main__":
    main()
