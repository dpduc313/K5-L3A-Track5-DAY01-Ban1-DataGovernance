"""T4 · Mẫu timeline Bước 2: giữ NGUYÊN thứ tự thẻ (không tự sắp = không làm hộ Bước 2), thêm cột trống."""
from __future__ import annotations

import pytest

from conftest import ASSIGN

pd = pytest.importorskip("pandas")

BLANK_COLS = ["thoi_diem", "ai_thay", "quyet_dinh", "nguoi_ky_le_ra"]


def _is_blank(series) -> bool:
    return series.isna().all() or (series.fillna("").astype(str).str.strip() == "").all()


def test_e401_cot_trong_va_giu_thu_tu_goc(lab, con, tmp_path):
    df = lab.timeline_template(con, out_dir=tmp_path)
    src = pd.read_csv(ASSIGN / "data" / "incident" / "event_cards.csv", encoding="utf-8")
    for c in ["card_id", "type", "text", *BLANK_COLS]:
        assert c in df.columns, f"thiếu cột {c}"
    for c in BLANK_COLS:
        assert _is_blank(df[c]), f"cột {c} phải để trống cho nhóm tự điền"
    assert list(df["card_id"]) == list(src["card_id"]), "không được tự sắp xếp thẻ: thứ tự là việc của nhóm"
    assert list(df["text"]) == list(src["text"]), "không được sửa/tóm tắt nội dung thẻ"


def test_e402_ghi_csv_vao_out_dir(lab, fake_con, tmp_path):
    lab.timeline_template(fake_con, out_dir=tmp_path)
    out = tmp_path / "timeline_ban1.csv"
    assert out.exists()
    back = pd.read_csv(out, encoding="utf-8-sig")
    assert list(back["card_id"]) == ["E3", "E1", "E2"]
    assert set(BLANK_COLS) <= set(back.columns)


def test_e403_khong_ghi_de_ban_nhom_da_dien(lab, fake_con, tmp_path):
    lab.timeline_template(fake_con, out_dir=tmp_path)
    out = tmp_path / "timeline_ban1.csv"
    out.write_text(out.read_text(encoding="utf-8-sig") + "# nhom da dien\n", encoding="utf-8")
    before = out.read_bytes()
    lab.timeline_template(fake_con, out_dir=tmp_path)  # overwrite mặc định False
    assert out.read_bytes() == before, "chạy lại không được xoá phần nhóm đã điền"
    lab.timeline_template(fake_con, out_dir=tmp_path, overwrite=True)
    assert out.read_bytes() != before
