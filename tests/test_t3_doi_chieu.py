"""T3 · Đối chiếu dashboard (fct_revenue_daily gộp tháng) với sổ cái (gl_revenue_monthly)."""
from __future__ import annotations

import pytest

pd = pytest.importorskip("pandas")

COLS = ["month", "channel", "revenue_vnd_dashboard", "revenue_vnd_gl", "chenh_lech_vnd", "chenh_lech_pct"]


def test_e301_cot_va_nguon(lab, con):
    df = lab.reconcile_dashboard_vs_gl(con)
    assert set(COLS) <= set(df.columns), f"thiếu cột {set(COLS) - set(df.columns)}"
    src = df.attrs.get("nguon")
    src = " | ".join(src) if isinstance(src, (list, tuple)) else str(src or "")
    for token in ("fct_revenue_daily", "gl_revenue_monthly"):
        assert token in src
    assert not any("ket_luan" in str(c) or "nguyen_nhan" in str(c) for c in df.columns)


def test_e302_phep_tinh_tren_so_gia(lab, fake_con):
    df = lab.reconcile_dashboard_vs_gl(fake_con)
    assert all(isinstance(m, str) and len(m) == 7 for m in df["month"]), "month dạng chuỗi 'YYYY-MM' như GL"
    df = df.set_index(["month", "channel"])
    jan_vi = df.loc[("2099-01", "VI")]
    assert jan_vi["revenue_vnd_dashboard"] == 1000
    assert jan_vi["revenue_vnd_gl"] == 2000
    assert jan_vi["chenh_lech_vnd"] == -1000          # dashboard − GL
    assert jan_vi["chenh_lech_pct"] == pytest.approx(-50.0)  # (dashboard − GL) / GL × 100
    assert df.loc[("2099-02", "VI")]["chenh_lech_vnd"] == 0
    xx = df.loc[("2099-01", "XX")]
    assert xx["chenh_lech_vnd"] == 10 and xx["chenh_lech_pct"] == pytest.approx(25.0)


def test_e303_moi_dong_gl_co_mot_dong_doi_chieu(lab, con):
    df = lab.reconcile_dashboard_vs_gl(con)
    n_gl = con.sql("SELECT count(*) FROM gl_revenue_monthly").fetchall()[0][0]
    assert len(df) >= n_gl
    assert df["revenue_vnd_gl"].notna().sum() == n_gl
    recomputed = df["revenue_vnd_dashboard"] - df["revenue_vnd_gl"]
    ok = df["revenue_vnd_gl"].notna() & df["revenue_vnd_dashboard"].notna()
    assert (recomputed[ok] == df.loc[ok, "chenh_lech_vnd"]).all()
