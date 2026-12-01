"""T5 · Vai trò Bước 3: assets_template() + validate_roles().

Các giá trị "hợp lệ" trong test là chức danh GIẢ ("Chức danh A"...), không phải đáp án vai trò.
"""
from __future__ import annotations

import pytest

pd = pytest.importorskip("pandas")

ROLE_COLS = ["owner_de_xuat", "steward_de_xuat", "custodian_de_xuat"]
FILL_COLS = [*ROLE_COLS, "ly_do", "thuat_ngu_luat_du_lieu"]
WARN_COLS = ["asset_id", "cot", "gia_tri", "van_de"]


def _blank(s):
    return s.isna().all() or (s.fillna("").astype(str).str.strip() == "").all()


def _df(owner="Chức danh A", steward="Chức danh B", custodian="Chức danh C",
        ly_do="lý do giả", thuat_ngu="chủ quản", n=1):
    return pd.DataFrame({
        "asset_id": [f"Z{i:02d}" for i in range(n)],
        "asset_name": ["tài sản giả"] * n,
        "owner_de_xuat": [owner] * n,
        "steward_de_xuat": [steward] * n,
        "custodian_de_xuat": [custodian] * n,
        "ly_do": [ly_do] * n,
        "thuat_ngu_luat_du_lieu": [thuat_ngu] * n,
    })


def test_e501_assets_template(lab, con, tmp_path):
    df = lab.assets_template(con, out_dir=tmp_path)
    n = con.sql("SELECT count(*) FROM assets").fetchall()[0][0]
    assert len(df) == n
    for c in ["asset_id", "asset_name", *FILL_COLS]:
        assert c in df.columns
    for c in FILL_COLS:
        assert _blank(df[c]), f"{c} phải để trống: agent không điền vai trò"
    out = tmp_path / "assets_roles_ban1.csv"
    assert out.exists()
    back = pd.read_csv(out, encoding="utf-8-sig")
    assert list(back["asset_id"]) == list(df["asset_id"])


def test_e502_assets_khong_ghi_de(lab, con, tmp_path):
    lab.assets_template(con, out_dir=tmp_path)
    out = tmp_path / "assets_roles_ban1.csv"
    out.write_text(out.read_text(encoding="utf-8-sig").replace(",,,,,", ",Chức danh A,,,,", 1), encoding="utf-8")
    before = out.read_bytes()
    lab.assets_template(con, out_dir=tmp_path)
    assert out.read_bytes() == before


def test_e503_hop_le_khong_canh_bao(lab):
    w = lab.validate_roles(_df())
    assert isinstance(w, pd.DataFrame)
    assert set(WARN_COLS) <= set(w.columns)
    assert len(w) == 0, w.to_string()


@pytest.mark.parametrize("bad", ["IT", "it", "Phòng IT", "IT ứng dụng", "phòng Gamma", "Khối Delta",
                                 "Ban Epsilon", "Đội Zeta", "Bộ phận Eta", "cả nhóm", "Cả nhóm",
                                 "Data Engineering"])
@pytest.mark.parametrize("col", ROLE_COLS)
def test_e504_bat_it_phong_ban_ca_nhom(lab, bad, col):
    df = _df(**{col.replace("_de_xuat", ""): bad})
    w = lab.validate_roles(df)
    assert ((w["cot"] == col) & (w["asset_id"] == "Z00")).any(), f"phải cảnh báo {col}={bad!r}"


@pytest.mark.parametrize("blank", ["", "   ", None, float("nan")])
@pytest.mark.parametrize("col", ROLE_COLS)
def test_e505_bat_o_trong(lab, blank, col):
    w = lab.validate_roles(_df(**{col.replace("_de_xuat", ""): blank}))
    assert ((w["cot"] == col)).any()


@pytest.mark.parametrize("multi", ["Chức danh A, Chức danh B", "Chức danh A và Chức danh B",
                                   "Chức danh A; Chức danh B", "Chức danh A / Chức danh B"])
def test_e506_bat_nhieu_nguoi(lab, multi):
    w = lab.validate_roles(_df(owner=multi))
    assert (w["cot"] == "owner_de_xuat").any()


def test_e507_thuat_ngu_va_ly_do(lab):
    for ok in ("chủ sở hữu", "Chủ quản", "không có"):
        assert len(lab.validate_roles(_df(thuat_ngu=ok))) == 0
    assert (lab.validate_roles(_df(thuat_ngu="xyz"))["cot"] == "thuat_ngu_luat_du_lieu").any()
    assert (lab.validate_roles(_df(thuat_ngu=""))["cot"] == "thuat_ngu_luat_du_lieu").any()
    assert (lab.validate_roles(_df(ly_do=""))["cot"] == "ly_do").any()


def test_e508_khong_sua_df_dau_vao(lab):
    df = _df(owner="IT", n=3)
    copy = df.copy()
    lab.validate_roles(df)
    pd.testing.assert_frame_equal(df, copy)


def test_e509_template_rong_thi_canh_bao_moi_o(lab, con, tmp_path):
    df = lab.assets_template(con, out_dir=tmp_path)
    w = lab.validate_roles(df)
    assert len(w) >= len(df) * len(ROLE_COLS)
