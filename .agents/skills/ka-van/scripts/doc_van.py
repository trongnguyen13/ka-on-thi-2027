"""Đọc riêng đề hoặc hướng dẫn chấm của kho Ngữ văn. Không ghi tệp."""
import argparse
import re
import sys
import unicodedata
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def doc(tep):
    with ZipFile(tep) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
    lines = []
    for p in root.iter(W + "p"):
        if p.find(".//" + W + "p") is not None:
            continue
        parts = []
        for el in p.iter():
            if el.tag == W + "t":
                parts.append(el.text or "")
            elif el.tag in (W + "br", W + "cr"):
                parts.append("\n")
            elif el.tag == W + "tab":
                parts.append(" ")
        s = "".join(parts).strip()
        if s:
            lines.append(s)
    return unicodedata.normalize("NFC", "\n".join(lines))


def lay(kho, so, phan):
    files = sorted(f for f in kho.glob(f"{so}.*.docx") if "THPT" in f.name.upper())
    if not files:
        raise ValueError(f"Không thấy đề {so} trong {kho}. Kiểm tra thư mục hoặc tệp được gửi.")
    if any(f.read_bytes() != files[0].read_bytes() for f in files[1:]):
        raise ValueError("Có nhiều bản khác nhau cùng số. Chọn tệp theo tên đầy đủ.")
    raw = doc(files[0])
    de, sep, cham = raw.partition("HƯỚNG DẪN CHẤM")
    if not sep or not cham.strip():
        raise ValueError("Chưa tách được hướng dẫn chấm. Cần kiểm tra bản Word.")
    de = de.split("KHUNG MA TRẬN")[0].strip()
    match = re.search(r"(?m)^II\..*6,0 điểm", de)
    if not match:
        raise ValueError("Chưa nhận ra phần viết. Cần kiểm tra bản Word.")
    result = {"de": de, "doc": de[:match.start()], "viet": de[match.start():],
              "cham": sep + cham}[phan]
    return result.strip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("so", type=int)
    parser.add_argument("phan", choices=["de", "doc", "viet", "cham"], nargs="?", default="de")
    parser.add_argument("--kho", type=Path, default=Path("TaiLieu/NguVan"))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(lay(args.kho, args.so, args.phan))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
