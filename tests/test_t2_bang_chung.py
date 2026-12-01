"""T2 · Bằng chứng Bước 1: các hàm evidence_* trả DataFrame thô, có nguồn, không gắn nhãn kết luận.

Kiểm trên dữ liệu GIẢ (fake_con) cho phép tính, và trên dữ liệu thật chỉ cho cấu trúc/nguồn/đối chiếu
với truy vấn trực tiếp. Không assert ngày lỗi, đối tác lỗi hay nguyên nhân.
"""
from __future__ import annotations

import re

import pytest

pd = pytest.importorskip("pandas")

FORBIDDEN_COL = re.compile(r"nguyen_nhan|root|cause|ket_luan|bat_thuong|anomal|nghi_van|suspect|is_error|co_loi|canh_bao")

EVIDENCE = {
    # tên hàm: (view phải xuất hiện trong nguồn, cột bắt buộc)
    "evidence_revenue_vi": ("fct_revenue_daily", ["booking_date", "partner_code", "revenue_vnd", "txn_count"]),
    "evidence_amount_stats": ("revenue_txn", ["booking_date", "partner_code", "currency", "export_version",
                                              "n_txn", "median_amount", "p25_amount", "p75_amount"]),
    "evidence_etl_not_success": ("etl_job_log", ["run_id", "job_name", "run_date", "started_at", "status",
                                                 "rows_in", "rows_out", "message"]),
    "evidence_tickets": ("tickets", ["ticket_id", "created_at", "status", "title", "description", "resolution"]),
    "evidence_emails": ("emails", ["sent_at", "sender", "subject", "body"]),
}


def nguon_text(df) -> str:
    src = df.attrs.get("nguon")
    assert src, "DataFrame phải có df.attrs['nguon'] (view + tệp CSV)"
    return " | ".join(src) if isinstance(src, (list, tuple)) else str(src)


@pytest.mark.parametrize("fn", list(EVIDENCE))
def test_e201_cot_nguon_va_khong_nhan_ket_luan(lab, con, labkit, fn):
    view, cols = EVIDENCE[fn]
    df = getattr(lab, fn)(con)
    assert isinstance(df, pd.DataFrame)
    missing = [c for c in cols if c not in df.columns]
    assert not missing, f"{fn} thiếu cột {missing}"
    src = nguon_text(df)
    assert view in src, f"nguồn của {fn} phải nêu view {view}"
    csv_name = labkit.TABLES[view].split("/")[-1]
    assert csv_name in src, f"nguồn của {fn} phải nêu tệp {csv_name}"
    bad = [c for c in df.columns if FORBIDDEN_COL.search(str(c).lower())]
    assert not bad, f"{fn} không được có cột gắn nhãn kết luận: {bad}"


def test_e202_revenue_vi_chi_kenh_vi_va_dung_tong(lab, fake_con):
    df = lab.evidence_revenue_vi(fake_con)
    # dữ liệu giả: kênh XX (50) phải bị loại; tổng VI = 100+200+300+400+1000
    assert df["revenue_vnd"].sum() == 2000
    assert df["txn_count"].sum() == 20
    assert len(df) == 5
    d = pd.to_datetime(df["booking_date"])
    assert d.is_monotonic_increasing


def test_e203_revenue_vi_khop_truy_van_truc_tiep(lab, con):
    df = lab.evidence_revenue_vi(con)
    direct = con.sql("SELECT sum(revenue_vnd) FROM fct_revenue_daily WHERE channel = 'VI'").fetchall()[0][0]
    assert df["revenue_vnd"].sum() == pytest.approx(direct)


def test_e204_amount_stats_tinh_dung_tren_so_gia(lab, fake_con):
    df = lab.evidence_amount_stats(fake_con)
    assert df["n_txn"].sum() == 7, "chỉ kênh VI (mặc định), không lẫn kênh khác"
    row = df[(pd.to_datetime(df["booking_date"]) == "2099-01-01") & (df["partner_code"] == "P1")]
    assert len(row) == 1
    assert row["median_amount"].iloc[0] == pytest.approx(20.0)  # median(10, 30)
    assert (df["p25_amount"] <= df["median_amount"]).all()
    assert (df["median_amount"] <= df["p75_amount"]).all()
    # tách theo export_version: ngày 02, P1 chỉ có version 2.0
    r2 = df[(pd.to_datetime(df["booking_date"]) == "2099-01-02") & (df["partner_code"] == "P1")]
    assert set(r2["export_version"].astype(float)) == {2.0}


def test_e205_amount_stats_dem_khop_du_lieu_that(lab, con):
    df = lab.evidence_amount_stats(con)
    direct = con.sql("SELECT count(*) FROM revenue_txn WHERE channel = 'VI'").fetchall()[0][0]
    assert int(df["n_txn"].sum()) == direct


def test_e206_etl_not_success(lab, fake_con, con):
    df = lab.evidence_etl_not_success(fake_con)
    assert set(df["run_id"]) == {"R1", "R3"}
    assert (df["status"] != "SUCCESS").all()
    assert pd.to_datetime(df["started_at"]).is_monotonic_increasing
    real = lab.evidence_etl_not_success(con)
    direct = con.sql("SELECT count(*) FROM etl_job_log WHERE status <> 'SUCCESS'").fetchall()[0][0]
    assert len(real) == direct


def test_e207_tickets_emails_sap_theo_thoi_gian(lab, fake_con, con):
    t = lab.evidence_tickets(fake_con)
    assert list(t["ticket_id"]) == ["K1", "K2"]
    e = lab.evidence_emails(fake_con)
    assert list(e["sender"]) == ["S1", "S2", "S3"]
    assert len(lab.evidence_tickets(con)) == con.sql("SELECT count(*) FROM tickets").fetchall()[0][0]
    assert len(lab.evidence_emails(con)) == con.sql("SELECT count(*) FROM emails").fetchall()[0][0]


def test_e208_khong_chep_cung_doi_tac_hay_ngay():
    """Mã nguồn lab không lọc cứng theo mã đối tác hay ngày cụ thể (tránh 'chỉ tay' vào đáp án Bước 1).

    Danh sách mã đối tác đọc động từ ref_partners.csv; không có mã nào được ghi trong test.
    """
    import csv

    from conftest import ASSIGN, LAB_FILE

    if not LAB_FILE.exists():
        pytest.fail("T1: chưa có lab/ban1_lab.py", pytrace=False)
    src = LAB_FILE.read_text(encoding="utf-8")
    with open(ASSIGN / "data" / "warehouse" / "ref_partners.csv", encoding="utf-8") as fh:
        codes = [r["partner_code"] for r in csv.DictReader(fh)]
    hits = [c for c in codes if re.search(rf"\b{re.escape(c)}\b", src)]
    hits += re.findall(r"\b20\d\d-\d\d-\d\d\b", src)
    assert not hits, f"không chép cứng mã đối tác/ngày vào lab: {hits}"
