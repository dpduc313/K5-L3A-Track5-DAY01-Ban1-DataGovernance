"""check_report.py - Công cụ kiểm tra tính đầy đủ về mặt hình thức của bài nộp."""
from __future__ import annotations

import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSIGNMENT_DIR = BASE_DIR / "_assignment"

if str(ASSIGNMENT_DIR) not in sys.path:
    sys.path.insert(0, str(ASSIGNMENT_DIR))

import labkit  # noqa: E402

_UNIT_PREFIX = re.compile(
    r"^(it|phòng|khối|ban|đội|bộ phận|team|nhóm|cả nhóm|data engineering)(\s+|$)",
    re.IGNORECASE,
)
_MULTI_PERSON = re.compile(r"[,;/+&]|\s+và\s+", re.IGNORECASE)

_CARD_PREFIXES = [
    "Tên kiểm soát",
    "Đặt ở đâu",
    "Ngưỡng hoặc điều kiện",
    "Người ký",
    "Tự động thế nào",
    "Bằng chứng để lại",
    "Đáng làm không",
]


def _strip_fenced_code(text: str) -> str:
    """Loại bỏ các dòng nằm trong khối fenced code (```)."""
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def _extract_part_a(text: str) -> str:
    """Tách đoạn văn bản thuộc Phần A (bỏ qua khối fenced code và các phần sau)."""
    cleaned = _strip_fenced_code(text)
    m_start = re.search(r"^##\s+Phần\s+A\b.*$", cleaned, flags=re.M)
    if not m_start:
        return cleaned
    rest = cleaned[m_start.end():]
    m_end = re.search(r"^##\s+", rest, flags=re.M)
    return rest[:m_end.start()] if m_end else rest


def check_report(folder: Path | str) -> list[dict]:
    """Kiểm tra hình thức thư mục bài nộp, trả về danh sách các vấn đề (LOI hoặc CANH_BAO)."""
    folder = Path(folder)
    issues: list[dict] = []

    # 1. Gọi labkit.check_submission (bắt buộc)
    sub_ok = labkit.check_submission(folder)
    if not sub_ok:
        issues.append({
            "muc_do": "LOI",
            "tep": "submission",
            "thong_diep": "labkit.check_submission phát hiện thiếu tệp hoặc còn chỗ '…' chưa điền",
        })

    report_path = folder / "REPORT.md"
    if not report_path.exists():
        issues.append({
            "muc_do": "LOI",
            "tep": "REPORT.md",
            "thong_diep": "Thiếu tệp REPORT.md",
        })
        return issues

    report_text = report_path.read_text(encoding="utf-8")
    part_a_lines = _extract_part_a(report_text).splitlines()

    # 2. Kiểm tra Phần A: đúng 7 dòng | 1 | ... | 7 | trong mục Phần A, không để trống ô Trả lời / Bằng chứng
    for k in range(1, 8):
        matching_lines = [l for l in part_a_lines if re.match(rf"^\|\s*{k}\s*\|", l)]
        if len(matching_lines) != 1:
            issues.append({
                "muc_do": "LOI",
                "tep": "REPORT.md",
                "thong_diep": f"Phần A thiếu hoặc thừa dòng câu hỏi {k}",
            })
        else:
            cells = matching_lines[0].split("|")
            tra_loi = cells[3].strip() if len(cells) > 3 else ""
            bang_chung = cells[4].strip() if len(cells) > 4 else ""
            if not tra_loi or tra_loi == "…":
                issues.append({
                    "muc_do": "LOI",
                    "tep": "REPORT.md",
                    "thong_diep": f"Phần A câu {k} để trống ô Trả lời",
                })
            if not bang_chung or bang_chung == "…":
                issues.append({
                    "muc_do": "LOI",
                    "tep": "REPORT.md",
                    "thong_diep": f"Phần A câu {k} để trống ô Bằng chứng",
                })

    # 3. Kiểm tra số thẻ kiểm soát (phải đúng 3 thẻ)
    card_sections = re.split(r"^###\s+Thẻ\s+", report_text, flags=re.M)[1:]
    if len(card_sections) != 3:
        issues.append({
            "muc_do": "LOI",
            "tep": "REPORT.md",
            "thong_diep": f"Số thẻ kiểm soát khác 3 (tìm thấy {len(card_sections)})",
        })

    # 4. Kiểm tra từng thẻ: đủ 7 mục theo tiền tố, không trống, người ký hợp lệ
    for idx, card in enumerate(card_sections, start=1):
        card_content = card.split("\n## ")[0]
        card_lines = [l.strip() for l in card_content.splitlines() if l.strip().startswith("|")]

        for prefix in _CARD_PREFIXES:
            found_line = None
            for cl in card_lines:
                parts = cl.split("|")
                if len(parts) >= 3 and parts[1].strip().startswith(prefix):
                    found_line = parts
                    break

            if found_line is None:
                issues.append({
                    "muc_do": "LOI",
                    "tep": "REPORT.md",
                    "thong_diep": f"Thẻ {idx} thiếu mục '{prefix}'",
                })
            else:
                val = found_line[2].strip()
                if not val or val == "…":
                    issues.append({
                        "muc_do": "LOI",
                        "tep": "REPORT.md",
                        "thong_diep": f"Thẻ {idx} để trống mục '{prefix}'",
                    })
                elif prefix == "Người ký":
                    if _UNIT_PREFIX.search(val):
                        issues.append({
                            "muc_do": "LOI",
                            "tep": "REPORT.md",
                            "thong_diep": f"Thẻ {idx} Người ký không hợp lệ: '{val}' (là đơn vị, không phải chức danh)",
                        })
                    elif _MULTI_PERSON.search(val):
                        issues.append({
                            "muc_do": "LOI",
                            "tep": "REPORT.md",
                            "thong_diep": f"Thẻ {idx} Người ký không hợp lệ: '{val}' (ghi nhiều người)",
                        })

    # 5. Cảnh báo (CANH_BAO): các cụm từ mơ hồ trong mọi tệp markdown
    for md_file in folder.rglob("*.md"):
        txt = md_file.read_text(encoding="utf-8")
        rel_name = md_file.relative_to(folder).as_posix()
        txt_lower = txt.lower()
        if "nâng cao nhận thức" in txt_lower:
            issues.append({
                "muc_do": "CANH_BAO",
                "tep": rel_name,
                "thong_diep": "Cảnh báo cụm mơ hồ: 'nâng cao nhận thức'",
            })
        if "chú ý hơn" in txt_lower:
            issues.append({
                "muc_do": "CANH_BAO",
                "tep": rel_name,
                "thong_diep": "Cảnh báo cụm mơ hồ: 'chú ý hơn'",
            })

    return issues


def main(argv: list[str] | None = None) -> int:
    """CLI cho công cụ check_report."""
    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        print("Sử dụng: python tools/check_report.py <thư_mục_nộp_bài>", file=sys.stderr)
        return 2

    folder = Path(argv[0])
    if not folder.exists() or not folder.is_dir():
        print(f"Lỗi: Thư mục không tồn tại: {folder}", file=sys.stderr)
        return 3

    issues = check_report(folder)

    errors = [i for i in issues if i["muc_do"] == "LOI"]
    warnings = [i for i in issues if i["muc_do"] == "CANH_BAO"]

    if errors:
        print(f"Phát hiện {len(errors)} LỖI:")
        for err in errors:
            print(f"  [LOI] {err['tep']}: {err['thong_diep']}")
    if warnings:
        print(f"Phát hiện {len(warnings)} CẢNH BÁO:")
        for warn in warnings:
            print(f"  [CANH_BAO] {warn['tep']}: {warn['thong_diep']}")

    if not errors and not warnings:
        print("ĐẠT: Bài nộp hợp lệ về mặt hình thức.")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
