"""T7 · Friday Afternoon Measurement: fam_sample() + fam_score()."""
from __future__ import annotations

import pytest

pd = pytest.importorskip("pandas")


def test_e701_lay_100_ban_ghi_nap_gan_nhat(lab, con, tmp_path):
    df = lab.fam_sample(con, out_dir=tmp_path)
    assert len(df) == 100
    assert "co_loi" in df.columns
    assert (df["co_loi"].fillna("").astype(str).str.strip() == "").all(), "co_loi để trống cho nhóm đánh dấu"
    data_cols = [c for c in df.columns if c != "co_loi"]
    assert 10 <= len(data_cols) <= 15, f"chọn 10–15 cột, đang có {len(data_cols)}"
    assert "txn_id" in data_cols and "loaded_at" in data_cols
    expected = [r[0] for r in con.sql(
        "SELECT txn_id FROM revenue_txn ORDER BY loaded_at DESC, txn_id DESC LIMIT 100").fetchall()]
    assert list(df["txn_id"]) == expected
    out = tmp_path / "fam_100_ban_ghi.csv"
    assert out.exists()
    assert len(pd.read_csv(out, encoding="utf-8-sig")) == 100


def test_e702_cot_tu_chon_va_gioi_han(lab, fake_con, tmp_path):
    cols = ["txn_id", "booking_date", "txn_ts", "city_code", "channel", "partner_code", "service_code",
            "fee_type", "amount", "currency", "export_version", "loaded_at"]
    df = lab.fam_sample(fake_con, n=3, columns=cols, out_dir=tmp_path)
    assert list(df.columns) == [*cols, "co_loi"]
    assert len(df) == 3
    with pytest.raises(ValueError):
        lab.fam_sample(fake_con, columns=cols[:5], out_dir=tmp_path, overwrite=True)
    with pytest.raises(ValueError):
        lab.fam_sample(fake_con, columns=cols + ["x"] * 4, out_dir=tmp_path, overwrite=True)


def test_e703_khong_ghi_de_ban_da_danh_dau(lab, fake_con, tmp_path):
    lab.fam_sample(fake_con, n=3, out_dir=tmp_path)
    out = tmp_path / "fam_100_ban_ghi.csv"
    df = pd.read_csv(out, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    df.loc[0, "co_loi"] = "x"
    df.to_csv(out, index=False, encoding="utf-8")
    before = out.read_bytes()
    lab.fam_sample(fake_con, n=3, out_dir=tmp_path)
    assert out.read_bytes() == before


def test_e704_fam_score_tren_csv_gia(lab, tmp_path):
    p = tmp_path / "fam_gia.csv"
    pd.DataFrame({"txn_id": [f"G{i}" for i in range(10)],
                  "co_loi": ["x", "", "X", None, "", "", "x", "", "", ""]}).to_csv(p, index=False)
    r = lab.fam_score(p)
    assert r["n"] == 10
    assert r["n_loi"] == 3
    assert r["n_sach"] == 7
    assert r["ti_le_sach"] == pytest.approx(0.7)


def test_e705_fam_score_loi_khi_thieu_cot(lab, tmp_path):
    p = tmp_path / "khong_co_cot.csv"
    pd.DataFrame({"txn_id": ["G1"]}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        lab.fam_score(p)
