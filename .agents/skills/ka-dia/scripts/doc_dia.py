"""Tra tệp theo mã KA, chỉ đọc học liệu từ thư mục đã chọn."""
import argparse
from pathlib import Path
import re
import sys
import unicodedata

def lookup():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ma", type=str.upper)
    parser.add_argument("--thu-muc", type=Path, default=Path("TaiLieu") / "Đia Ly")
    parser.add_argument("--chua", action="store_true", help="Đọc cả phần đáp án khi chữa")
    parser.add_argument("--trang", type=int, help="Trang PDF, bắt đầu từ 1")
    args = parser.parse_args()
    index = Path(__file__).resolve().parents[1] / "references" / "kho-dia.md"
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
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("Thiếu pypdf. Có thể xem trực tiếp trang PDF theo bảng tra.")
    args, path, row = lookup()
    pdf = PdfReader(path)
    boundary = int(row[4].rstrip("*"))
    if args.trang is not None and not 1 <= args.trang <= len(pdf.pages):
        sys.exit("Số trang nằm ngoài tài liệu.")
    if args.trang and not args.chua and args.trang > boundary:
        sys.exit("Trang thuộc phần chữa.")
    print(args.ma, path.name)
    for number, page in enumerate(pdf.pages, 1):
        if args.trang and number != args.trang:
            continue
        if not args.chua and number > boundary:
            break
        text = unicodedata.normalize("NFC", page.extract_text() or "")
        if not args.chua:
            split = re.split(r"hướng\s+dẫn\s+giải\s+chi\s+tiết", text, maxsplit=1, flags=re.I)
            if number == boundary and len(split) == 1:
                sys.exit("Không tìm thấy ranh giới lời giải, kiểm tra trực tiếp trang PDF.")
            text = split[0]
        if text.strip():
            print(f"\n[Trang PDF {number}]\n{text.strip()}")

if __name__ == "__main__":
    main()
