"""ban1_lab.py - Module hỗ trợ lab mở rộng Data Governance cho nhóm Ban1."""
from __future__ import annotations

import math
import numbers
import re
import sys
from pathlib import Path
import pandas as pd

sys.dont_write_bytecode = True

BASE_DIR = Path(__file__).resolve().parent.parent
ASSIGNMENT_DIR = BASE_DIR / "_assignment"
OUT_DIR = BASE_DIR / "lab" / "out"

if str(ASSIGNMENT_DIR) not in sys.path:
    sys.path.insert(0, str(ASSIGNMENT_DIR))

import labkit  # noqa: E402


def check_manifest(verbose: bool = False) -> bool:
    """Đối chiếu dữ liệu với data/MANIFEST.json."""
    if str(ASSIGNMENT_DIR) not in sys.path:
        sys.path.insert(0, str(ASSIGNMENT_DIR))
    return labkit.check_manifest(verbose=verbose)


def connect(verbose: bool = False):
    """Mở kết nối DuckDB tới dữ liệu CaseCo, raise RuntimeError nếu lệch MANIFEST."""
    if str(ASSIGNMENT_DIR) not in sys.path:
        sys.path.insert(0, str(ASSIGNMENT_DIR))
    if not check_manifest(verbose=verbose):
        raise RuntimeError("Dữ liệu lệch MANIFEST")
    return labkit.connect(verbose=verbose)


# ------------------------------------------------------------------ T2: Bằng chứng Bước 1
def evidence_revenue_vi(con) -> pd.DataFrame:
    """Bằng chứng doanh thu kênh VI theo ngày và đối tác."""
    query = """
        SELECT booking_date, partner_code, revenue_vnd, txn_count
        FROM fct_revenue_daily
        WHERE channel = 'VI'
        ORDER BY booking_date, partner_code
    """
    df = con.sql(query).df()
    df.attrs["nguon"] = ["fct_revenue_daily (data/warehouse/fct_revenue_daily.csv)"]
    return df


def evidence_amount_stats(con, channel: str = "VI") -> pd.DataFrame:
    """Thống kê amount (trung vị, tứ phân vị) theo ngày, đối tác, phiên bản export."""
    if not isinstance(channel, str):
        raise ValueError("channel phải là chuỗi")
    safe_channel = channel.replace("'", "''")
    query = f"""
        SELECT booking_date, partner_code, currency, export_version,
               count(*) as n_txn,
               quantile_cont(amount, 0.5) as median_amount,
               quantile_cont(amount, 0.25) as p25_amount,
               quantile_cont(amount, 0.75) as p75_amount
        FROM revenue_txn
        WHERE channel = '{safe_channel}'
        GROUP BY booking_date, partner_code, currency, export_version
        ORDER BY booking_date, partner_code
    """
    df = con.sql(query).df()
    df.attrs["nguon"] = ["revenue_txn (data/warehouse/revenue_txn.csv)"]
    return df


def evidence_etl_not_success(con) -> pd.DataFrame:
    """Các lần chạy ETL không thành công."""
    query = """
        SELECT run_id, job_name, run_date, data_date, started_at, ended_at, status, rows_in, rows_out, message, triggered_by
        FROM etl_job_log
        WHERE status <> 'SUCCESS'
        ORDER BY started_at
    """
    df = con.sql(query).df()
    df.attrs["nguon"] = ["etl_job_log (data/incident/etl_job_log.csv)"]
    return df


def evidence_tickets(con) -> pd.DataFrame:
    """Danh sách tickets sắp theo thời gian tạo."""
    query = """
        SELECT ticket_id, created_at, created_by, team, assignee, status, title, description, closed_at, resolution
        FROM tickets
        ORDER BY created_at
    """
    df = con.sql(query).df()
    df.attrs["nguon"] = ["tickets (data/incident/tickets.csv)"]
    return df


def evidence_emails(con) -> pd.DataFrame:
    """Danh sách emails sắp theo thời gian gửi."""
    query = """
        SELECT *
        FROM emails
        ORDER BY sent_at
    """
    df = con.sql(query).df()
    df.attrs["nguon"] = ["emails (data/incident/emails.csv)"]
    return df


# ------------------------------------------------------------------ T3: Đối chiếu dashboard & GL
def reconcile_dashboard_vs_gl(con) -> pd.DataFrame:
    """Đối chiếu doanh thu dashboard (fct_revenue_daily gộp tháng) với sổ cái GL."""
    query = """
        WITH dash AS (
            SELECT substr(cast(booking_date as varchar), 1, 7) AS month,
                   channel,
                   sum(revenue_vnd) AS revenue_vnd_dashboard
            FROM fct_revenue_daily
            GROUP BY 1, 2
        )
        SELECT coalesce(g.month, d.month) AS month,
               coalesce(g.channel, d.channel) AS channel,
               d.revenue_vnd_dashboard,
               g.revenue_vnd_gl,
               (d.revenue_vnd_dashboard - g.revenue_vnd_gl) AS chenh_lech_vnd,
               CASE
                   WHEN g.revenue_vnd_gl IS NOT NULL AND g.revenue_vnd_gl != 0
                   THEN (d.revenue_vnd_dashboard - g.revenue_vnd_gl) / g.revenue_vnd_gl * 100.0
                   ELSE NULL
               END AS chenh_lech_pct
        FROM gl_revenue_monthly g
        FULL OUTER JOIN dash d ON g.month = d.month AND g.channel = d.channel
        ORDER BY month, channel
    """
    df = con.sql(query).df()
    df.attrs["nguon"] = [
        "fct_revenue_daily (data/warehouse/fct_revenue_daily.csv)",
        "gl_revenue_monthly (data/warehouse/gl_revenue_monthly.csv)",
    ]
    return df


# ------------------------------------------------------------------ T4: Timeline template
def timeline_template(con, out_dir: Path | None = None, overwrite: bool = False) -> pd.DataFrame:
    """Xuất mẫu timeline từ event_cards, giữ nguyên thứ tự gốc, thêm cột trống."""
    df = con.sql("SELECT card_id, type, text FROM event_cards").df()
    df["thoi_diem"] = None
    df["ai_thay"] = None
    df["quyet_dinh"] = None
    df["nguoi_ky_le_ra"] = None

    target_dir = Path(out_dir) if out_dir is not None else OUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_file = target_dir / "timeline_ban1.csv"
    if out_file.exists() and not overwrite:
        print(f"Tệp {out_file} đã tồn tại, không ghi đè.")
    else:
        df.to_csv(out_file, index=False, encoding="utf-8-sig")

    df.attrs["nguon"] = ["event_cards (data/incident/event_cards.csv)"]
    return df


# ------------------------------------------------------------------ T5: Assets template & validation
_ROLE_COLS = ["owner_de_xuat", "steward_de_xuat", "custodian_de_xuat"]
_FILL_COLS = [*_ROLE_COLS, "ly_do", "thuat_ngu_luat_du_lieu"]
_UNIT_PREFIX = re.compile(
    r"^(it|phòng|khối|ban|đội|bộ phận|team|nhóm|cả nhóm|data engineering)(\s+|$)",
    re.IGNORECASE,
)
_MULTI_PERSON = re.compile(r"[,;/+&]|\s+và\s+", re.IGNORECASE)


def assets_template(con, out_dir: Path | None = None, overwrite: bool = False) -> pd.DataFrame:
    """Xuất mẫu assets với các cột vai trò để trống."""
    df = con.sql("SELECT * FROM assets").df()
    for col in _FILL_COLS:
        df[col] = None

    target_dir = Path(out_dir) if out_dir is not None else OUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_file = target_dir / "assets_roles_ban1.csv"
    if out_file.exists() and not overwrite:
        print(f"Tệp {out_file} đã tồn tại, không ghi đè.")
    else:
        df.to_csv(out_file, index=False, encoding="utf-8-sig")

    df.attrs["nguon"] = ["assets (data/assets/data_assets.csv)"]
    return df


def _is_missing_cell(val) -> bool:
    """Kiểm tra giá trị ô là None/NaN/chuỗi trống, xử lý an toàn với kiểu không phải scalar."""
    if val is None or val is pd.NA:
        return True
    if isinstance(val, (list, dict, tuple, set)):
        return False
    if isinstance(val, str):
        return not val.strip()
    try:
        res = pd.isna(val)
        return res is pd.NA or (not hasattr(res, "__len__") and bool(res))
    except (TypeError, ValueError):
        return False


def _validate_finite_non_neg(val, name: str):
    """Kiểm tra val là số thực hữu hạn không âm (không phải bool)."""
    if val is None:
        raise ValueError(f"{name} không được là None")
    if isinstance(val, bool) or type(val).__name__ == "bool_" or not isinstance(val, numbers.Real):
        raise ValueError(f"{name} phải là số thực")
    if not math.isfinite(float(val)):
        raise ValueError(f"{name} phải là số hữu hạn (không NaN/inf)")
    if val < 0:
        raise ValueError(f"{name} không được âm")
    return val


def validate_roles(df: pd.DataFrame) -> pd.DataFrame:
    """Kiểm tra tính hợp lệ của các cột vai trò đề xuất trong DataFrame assets."""
    required_cols = ["asset_id", *_FILL_COLS]
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Thiếu cột bắt buộc trong bảng vai trò: {missing_cols}")

    issues: list[dict] = []
    valid_thuat_ngu = {"chủ sở hữu", "chủ quản", "không có"}

    for _, row in df.iterrows():
        aid = row["asset_id"]

        for col in _ROLE_COLS:
            val = row[col]
            if _is_missing_cell(val):
                issues.append({
                    "asset_id": aid,
                    "cot": col,
                    "gia_tri": val,
                    "van_de": "Ô trống",
                })
            elif not isinstance(val, str):
                issues.append({
                    "asset_id": aid,
                    "cot": col,
                    "gia_tri": val,
                    "van_de": "Giá trị không phải chuỗi hợp lệ",
                })
            else:
                v_clean = val.strip()
                if _UNIT_PREFIX.search(v_clean):
                    issues.append({
                        "asset_id": aid,
                        "cot": col,
                        "gia_tri": val,
                        "van_de": "Đơn vị, không phải chức danh",
                    })
                elif _MULTI_PERSON.search(v_clean):
                    issues.append({
                        "asset_id": aid,
                        "cot": col,
                        "gia_tri": val,
                        "van_de": "Ghi đúng một chức danh",
                    })

        # Kiểm tra ly_do
        ly_do = row["ly_do"]
        if _is_missing_cell(ly_do):
            issues.append({
                "asset_id": aid,
                "cot": "ly_do",
                "gia_tri": ly_do,
                "van_de": "Lý do để trống",
            })
        elif not isinstance(ly_do, str):
            issues.append({
                "asset_id": aid,
                "cot": "ly_do",
                "gia_tri": ly_do,
                "van_de": "Lý do không phải chuỗi hợp lệ",
            })

        # Kiểm tra thuat_ngu_luat_du_lieu
        tn = row["thuat_ngu_luat_du_lieu"]
        if _is_missing_cell(tn):
            issues.append({
                "asset_id": aid,
                "cot": "thuat_ngu_luat_du_lieu",
                "gia_tri": tn,
                "van_de": "Thuật ngữ luật dữ liệu để trống",
            })
        elif not isinstance(tn, str):
            issues.append({
                "asset_id": aid,
                "cot": "thuat_ngu_luat_du_lieu",
                "gia_tri": tn,
                "van_de": "Thuật ngữ luật dữ liệu không phải chuỗi hợp lệ",
            })
        elif tn.strip().lower() not in valid_thuat_ngu:
            issues.append({
                "asset_id": aid,
                "cot": "thuat_ngu_luat_du_lieu",
                "gia_tri": tn,
                "van_de": "Thuật ngữ luật dữ liệu không hợp lệ",
            })

    if not issues:
        return pd.DataFrame(columns=["asset_id", "cot", "gia_tri", "van_de"])
    return pd.DataFrame(issues)


# ------------------------------------------------------------------ T6: Chi phí Bước 4
def cost_model(params: dict) -> dict:
    """Mô hình tính toán chi phí C = C_hong + C_lam_lai + C_co_hoi."""
    required_keys = {"C_hong", "C_lam_lai", "C_co_hoi"}
    if set(params.keys()) != required_keys:
        raise ValueError(f"params phải có đúng 3 khoá: {required_keys}")

    for k in required_keys:
        if not isinstance(params[k], list):
            raise ValueError(f"{k} phải là list")

    def _val_item(item: dict):
        if not isinstance(item, dict):
            raise ValueError("Mỗi mục phải là dict")
        if "ten" not in item or "thap" not in item or "cao" not in item:
            raise ValueError("Thiếu trường bắt buộc trong mục")

        nguon = item.get("nguon")
        gia_dinh = item.get("gia_dinh")
        has_src = (isinstance(nguon, str) and bool(nguon.strip())) or (
            isinstance(gia_dinh, str) and bool(gia_dinh.strip())
        )
        if not has_src:
            raise ValueError("Mục phải có ít nhất nguồn hoặc giả định")

        thap = _validate_finite_non_neg(item["thap"], "thap")
        cao = _validate_finite_non_neg(item["cao"], "cao")
        if thap > cao:
            raise ValueError("thap không được lớn hơn cao")

    for k in required_keys:
        for it in params[k]:
            _val_item(it)

    res: dict = {}
    for k in ("C_hong", "C_lam_lai", "C_co_hoi"):
        items = params[k]
        if not items:
            res[k] = (0, 0)
        else:
            lo = sum(it["thap"] for it in items)
            hi = sum(it["cao"] for it in items)
            res[k] = (lo, hi)

    res["C"] = (
        res["C_hong"][0] + res["C_lam_lai"][0] + res["C_co_hoi"][0],
        res["C_hong"][1] + res["C_lam_lai"][1] + res["C_co_hoi"][1],
    )

    bang_rows = []
    for k in ("C_hong", "C_lam_lai", "C_co_hoi"):
        for it in params[k]:
            bang_rows.append({
                "thanh_phan": k,
                "ten": it["ten"],
                "thap": it["thap"],
                "cao": it["cao"],
                "nguon": it.get("nguon"),
                "gia_dinh": it.get("gia_dinh"),
            })
    res["bang"] = pd.DataFrame(
        bang_rows,
        columns=["thanh_phan", "ten", "thap", "cao", "nguon", "gia_dinh"],
    )
    return res


def rework_cost_from_effort(effort_df: pd.DataFrame, don_gia: dict) -> pd.DataFrame:
    """Tính chi phí làm lại từ bảng effort và đơn giá các đội."""
    if not isinstance(don_gia, dict):
        raise ValueError("don_gia phải là dict")
    if "team" not in effort_df.columns or "hours" not in effort_df.columns:
        raise ValueError("effort_df thiếu cột bắt buộc 'team' hoặc 'hours'")

    for tm, rate_info in don_gia.items():
        if not isinstance(rate_info, dict) or "gia_tri" not in rate_info:
            raise ValueError(f"Đơn giá của {tm} thiếu gia_tri")
        _validate_finite_non_neg(rate_info["gia_tri"], f"Đơn giá của {tm}")
        nguon = rate_info.get("nguon")
        gia_dinh = rate_info.get("gia_dinh")
        has_src = (isinstance(nguon, str) and bool(nguon.strip())) or (
            isinstance(gia_dinh, str) and bool(gia_dinh.strip())
        )
        if not has_src:
            raise ValueError(f"Đơn giá của {tm} thiếu nguồn hoặc giả định")

    df = effort_df.copy()
    for _, row in df.iterrows():
        hrs = row["hours"]
        if not _is_missing_cell(hrs):
            _validate_finite_non_neg(hrs, f"Giờ công của {row['team']}")

    rows_with_hours = df[df["hours"].notna()]
    for tm in rows_with_hours["team"].unique():
        if tm not in don_gia:
            raise ValueError(f"Đội {tm} có giờ nhưng không có đơn giá")

    rates: list[float] = []
    costs: list[float] = []
    notes: list[str] = []

    for _, row in df.iterrows():
        tm = row["team"]
        hrs = row["hours"]
        rate_entry = don_gia.get(tm)
        if rate_entry is not None:
            r_val = float(rate_entry["gia_tri"])
            rates.append(r_val)
        else:
            r_val = float("nan")
            rates.append(r_val)

        if _is_missing_cell(hrs):
            costs.append(float("nan"))
            notes.append("cần giả định")
        else:
            costs.append(float(hrs) * r_val)
            notes.append("")

    df["don_gia_vnd_gio"] = rates
    df["chi_phi_vnd"] = costs
    df["ghi_chu"] = notes
    return df


def worth_it(cost_per_run, runs, prob, damage) -> dict:
    """So sánh chi phí kiểm soát và rủi ro kỳ vọng."""
    cpr = float(_validate_finite_non_neg(cost_per_run, "cost_per_run"))
    rns = float(_validate_finite_non_neg(runs, "runs"))
    prb = float(_validate_finite_non_neg(prob, "prob"))
    dmg = float(_validate_finite_non_neg(damage, "damage"))
    if not (0.0 <= prb <= 1.0):
        raise ValueError("Xác suất phải trong khoảng [0, 1]")

    chi_phi_kiem_soat = cpr * rns
    rui_ro_ky_vong = prb * dmg
    dang_lam = bool(chi_phi_kiem_soat < rui_ro_ky_vong)

    return {
        "chi_phi_kiem_soat": chi_phi_kiem_soat,
        "rui_ro_ky_vong": rui_ro_ky_vong,
        "dang_lam": dang_lam,
    }


# ------------------------------------------------------------------ T7: FAM
_FAM_DEFAULT_COLS = [
    "txn_id", "booking_date", "txn_ts", "city_code", "channel",
    "partner_code", "service_code", "rider_segment", "fee_type",
    "amount", "currency", "source_system", "export_version", "loaded_at",
]


def fam_sample(
    con,
    n: int = 100,
    columns: list | None = None,
    out_dir: Path | None = None,
    overwrite: bool = False,
) -> pd.DataFrame:
    """Trích mẫu n bản ghi nạp gần nhất để làm Friday Afternoon Measurement."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n phải là số nguyên không âm")
    if columns is not None:
        if not isinstance(columns, (list, tuple)):
            raise ValueError("columns phải là list")
        if len(columns) < 10 or len(columns) > 15:
            raise ValueError("columns phải có từ 10 đến 15 cột")
        if len(set(columns)) != len(columns):
            raise ValueError("columns không được trùng lặp")
        chosen_cols = list(columns)
    else:
        chosen_cols = list(_FAM_DEFAULT_COLS)

    df_full = con.sql(
        f"SELECT * FROM revenue_txn ORDER BY loaded_at DESC, txn_id DESC LIMIT {n}"
    ).df()

    df = df_full[chosen_cols].copy()
    df["co_loi"] = None

    target_dir = Path(out_dir) if out_dir is not None else OUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_file = target_dir / "fam_100_ban_ghi.csv"
    if out_file.exists() and not overwrite:
        print(f"Tệp {out_file} đã tồn tại, không ghi đè.")
    else:
        df.to_csv(out_file, index=False, encoding="utf-8-sig")

    df.attrs["nguon"] = ["revenue_txn (data/warehouse/revenue_txn.csv)"]
    return df


def fam_score(csv_path: str | Path) -> dict:
    """Tính điểm chất lượng dữ liệu từ tệp mẫu FAM đã được đánh dấu."""
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    if "co_loi" not in df.columns:
        raise ValueError("Tệp CSV thiếu cột 'co_loi'")

    n = len(df)
    n_loi = sum(1 for v in df["co_loi"] if pd.notna(v) and str(v).strip() != "")
    n_sach = n - n_loi
    ti_le_sach = (n_sach / n) if n > 0 else 0.0

    return {
        "n": n,
        "n_loi": n_loi,
        "n_sach": n_sach,
        "ti_le_sach": ti_le_sach,
    }
