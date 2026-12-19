"""Hoàn thiện phông trong PDF do Tectonic xuất, giữ nguyên hình và bố cục."""

import argparse
from pathlib import Path

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject


# Bảng mã TeX math extension của CMEX10 cho các dấu dùng trong báo cáo.
# Mỗi cỡ ngoặc, căn, tổng và tích phân dùng chung một ký tự Unicode.
CMEX = {
    0x00: "(", 0x01: ")", 0x12: "(", 0x13: ")", 0x20: "(", 0x21: ")",
    0x50: "∑", 0x58: "∑", 0x52: "∫", 0x5A: "∫", 0x62: "ˆ",
    0x70: "√", 0x73: "√",
}


def math_unicode():
    """Tạo ToUnicode cho phông ký hiệu một byte, không thay đổi nét vẽ."""
    mapping = "\n".join(f"<{code:02X}> <{ord(char):04X}>" for code, char in CMEX.items())
    stream = DecodedStreamObject()
    stream.set_data(f"""/CIDInit /ProcSet findresource begin
12 dict begin
begincmap
/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def
/CMapName /CMEX10-UCS def
/CMapType 2 def
1 begincodespacerange
<00> <FF>
endcodespacerange
{len(CMEX)} beginbfchar
{mapping}
endbfchar
endcmap
CMapName currentdict /CMap defineresource pop
end
end
""".encode("ascii"))
    return stream


def trim_unused_font(form):
    """Bỏ lệnh khởi tạo Helvetica rỗng mà ReportLab thêm trước khi vẽ hình."""
    fonts = form["/Resources"].get("/Font")
    if not fonts or "/F1" not in fonts.get_object():
        return
    fonts = fonts.get_object()
    if fonts["/F1"].get("/BaseFont") != "/Helvetica":
        return
    content = form.get_data()
    empty = b"BT /F1 12 Tf 14.4 TL ET"
    rest = content.replace(empty, b"", 1)
    if empty in content and b"/F1" not in rest:
        form.set_data(rest)
        del fonts["/F1"]


def finish(source, output):
    """Giữ cấu trúc tài liệu, dấu trang và liên kết của bản gốc."""
    if source.resolve() == output.resolve():
        raise ValueError("Hãy chọn hai đường dẫn PDF khác nhau.")
    pdf = PdfWriter(clone_from=source)
    for page in pdf.pages:
        resources = page["/Resources"]
        for ref in resources["/Font"].values():
            font = ref.get_object()
            if (font.get("/Subtype") == "/Type1"
                    and str(font.get("/BaseFont")).endswith("+CMEX10")
                    and "/ToUnicode" not in font and "/Encoding" not in font):
                font[NameObject("/ToUnicode")] = pdf._add_object(math_unicode())
        if "/XObject" in resources:
            for ref in resources["/XObject"].values():
                obj = ref.get_object()
                if obj.get("/Subtype") == "/Form" and "/Resources" in obj:
                    trim_unused_font(obj)
    # Loại các đối tượng Helvetica không còn được hình nào tham chiếu.
    pdf.compress_identical_objects(remove_duplicates=False, remove_unreferenced=True)
    pdf.write(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    finish(args.source, args.output)
