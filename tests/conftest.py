"""Fixture chung cho evals nghiệm thu lab mở rộng Ban1.

Nguyên tắc (xem .ai/02-evals.md):
- KHÔNG mã hoá đáp án lab (nguyên nhân gốc, ngày lỗi, đối tác lỗi, vai trò đúng, con số chi phí).
- Chỉ kiểm cấu trúc, kiểu, cột, nguồn, hành vi lỗi, và phép tính trên số liệu GIẢ do test tự đưa vào.
- Không đọc nội dung thật của capstone/Ban1; REPORT.md giả dựng từ _assignment/REPORT_TEMPLATE.md trong tmp_path.
- Không ghi gì vào _assignment/ (kể cả __pycache__): tắt bytecode cho tiến trình test.
"""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True  # import labkit không được sinh _assignment/labkit/__pycache__

REPO = Path(__file__).resolve().parent.parent
ASSIGN = REPO / "_assignment"
LAB_FILE = REPO / "lab" / "ban1_lab.py"
NOTEBOOK = REPO / "lab" / "ban1_lab_mo_rong.ipynb"
CHECK_REPORT = REPO / "tools" / "check_report.py"
TEMPLATE = ASSIGN / "REPORT_TEMPLATE.md"

_IGNORED_PARTS = {"__pycache__", ".ipynb_checkpoints"}


def snapshot_tree(root: Path) -> dict[str, tuple[int, str]]:
    """Ảnh chụp {đường dẫn tương đối: (byte, sha256)} của mọi tệp dưới ``root``, bỏ cache."""
    out: dict[str, tuple[int, str]] = {}
    if not root.exists():
        return out
    for p in sorted(root.rglob("*")):
        if not p.is_file() or _IGNORED_PARTS & set(p.parts) or ".git" in p.parts:
            continue
        out[p.relative_to(root).as_posix()] = (p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())
    return out


_ASSIGN_SNAPSHOT: dict[str, tuple[int, str]] = {}


def pytest_sessionstart(session):  # noqa: D401
    """Chụp _assignment/ trước khi chạy test để test_zz_rang_buoc so lại."""
    _ASSIGN_SNAPSHOT.update(snapshot_tree(ASSIGN))


@pytest.fixture(scope="session")
def assign_snapshot_before() -> dict[str, tuple[int, str]]:
    return dict(_ASSIGN_SNAPSHOT)


def _load_module(name: str, path: Path, ticket: str):
    if not path.exists():
        pytest.fail(f"{ticket}: chưa có {path.relative_to(REPO).as_posix()}", pytrace=False)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def labkit():
    """labkit của đề (chỉ đọc)."""
    pytest.importorskip("duckdb")
    if str(ASSIGN) not in sys.path:
        sys.path.insert(0, str(ASSIGN))
    import labkit as L  # noqa: WPS433

    return L


@pytest.fixture(scope="session")
def lab(labkit):
    """Module lab/ban1_lab.py của nhóm (T1). Fail rõ ràng nếu chưa có."""
    pytest.importorskip("pandas")
    return _load_module("ban1_lab", LAB_FILE, "T1")


@pytest.fixture(scope="session")
def con(lab):
    """Kết nối thật tới dữ liệu CaseCo qua lab.connect()."""
    return lab.connect(verbose=False)


@pytest.fixture(scope="session")
def check_report_mod(labkit):
    """Module tools/check_report.py (T9)."""
    return _load_module("check_report", CHECK_REPORT, "T9")


# ---------------------------------------------------------------- dữ liệu GIẢ
@pytest.fixture()
def fake_con():
    """DuckDB trong bộ nhớ có view cùng tên/schema với CaseCo nhưng số liệu GIẢ do test đặt."""
    duckdb = pytest.importorskip("duckdb")
    pd = pytest.importorskip("pandas")
    c = duckdb.connect()
    fct = pd.DataFrame({
        "booking_date": pd.to_datetime(["2099-01-01", "2099-01-01", "2099-01-02", "2099-01-02", "2099-02-01", "2099-01-01"]),
        "channel": ["VI", "VI", "VI", "VI", "VI", "XX"],
        "partner_code": ["P1", "P2", "P1", "P2", "P1", None],
        "revenue_vnd": [100, 200, 300, 400, 1000, 50],
        "txn_count": [1, 2, 3, 4, 10, 5],
        "job_name": ["job"] * 6,
    })
    gl = pd.DataFrame({
        "month": ["2099-01", "2099-02", "2099-01"],
        "channel": ["VI", "VI", "XX"],
        "revenue_vnd_gl": [2000, 1000, 40],
        "source": ["gia lap"] * 3,
    })
    txn = pd.DataFrame({
        "txn_id": [f"T{i:03d}" for i in range(1, 9)],
        "booking_date": pd.to_datetime(["2099-01-01"] * 4 + ["2099-01-02"] * 4),
        "txn_ts": pd.to_datetime(["2099-01-01 08:00"] * 4 + ["2099-01-02 08:00"] * 4),
        "city_code": ["C1"] * 8,
        "channel": ["VI"] * 7 + ["XX"],
        "partner_code": ["P1", "P1", "P2", "P2", "P1", "P1", "P2", None],
        "service_code": ["S1"] * 8,
        "rider_id": [f"R{i}" for i in range(8)],
        "rider_segment": ["SEG"] * 8,
        "fee_type": ["F"] * 8,
        "amount": [10.0, 30.0, 100.0, 300.0, 1.0, 3.0, 5.0, 7.0],
        "currency": ["VND"] * 8,
        "source_system": ["SYS"] * 8,
        "export_version": [1.0, 1.0, 1.0, 1.0, 2.0, 2.0, 1.0, 1.0],
        "source_file": ["f.csv"] * 8,
        "loaded_at": pd.to_datetime(["2099-01-02 01:00"] * 4 + ["2099-01-03 01:00"] * 4),
    })
    etl = pd.DataFrame({
        "run_id": ["R1", "R2", "R3", "R4"],
        "job_name": ["j"] * 4,
        "run_date": pd.to_datetime(["2099-01-03", "2099-01-01", "2099-01-02", "2099-01-04"]),
        "data_date": pd.to_datetime(["2099-01-02", "2098-12-31", "2099-01-01", "2099-01-03"]),
        "started_at": pd.to_datetime(["2099-01-03 01:00", "2099-01-01 01:00", "2099-01-02 01:00", "2099-01-04 01:00"]),
        "ended_at": pd.to_datetime(["2099-01-03 01:05", "2099-01-01 01:05", "2099-01-02 01:05", "2099-01-04 01:05"]),
        "status": ["WARN_GIA", "SUCCESS", "FAILED", "SUCCESS"],
        "rows_in": [1, 1, 1, 1], "rows_out": [1, 1, 0, 1],
        "message": ["m", None, "m", None], "triggered_by": ["s"] * 4,
    })
    tickets = pd.DataFrame({
        "ticket_id": ["K2", "K1"], "created_at": pd.to_datetime(["2099-01-05 10:00", "2099-01-01 10:00"]),
        "created_by": ["x", "y"], "team": ["t", "t"], "assignee": ["a", "a"], "status": ["Open", "Closed"],
        "title": ["t2", "t1"], "description": ["d", "d"], "closed_at": [None, "2099-01-02 10:00"],
        "resolution": [None, "r"],
    })
    emails = pd.DataFrame({
        "sent_at": pd.to_datetime(["2099-01-03 09:00", "2099-01-01 09:00", "2099-01-02 09:00"]),
        "sender": ["S3", "S1", "S2"], "to": ["a@x.example"] * 3, "cc": [None] * 3,
        "subject": ["s3", "s1", "s2"], "body": ["b3", "b1", "b2"],
    })
    cards = pd.DataFrame({"card_id": ["E3", "E1", "E2"], "type": ["email", "log", "ticket"],
                          "text": ["the gia 3", "the gia 1", "the gia 2"]})
    for name, df in {"fct_revenue_daily": fct, "gl_revenue_monthly": gl, "revenue_txn": txn,
                     "etl_job_log": etl, "tickets": tickets, "emails": emails, "event_cards": cards}.items():
        c.register(f"_{name}_df", df)
        c.sql(f"CREATE VIEW {name} AS SELECT * FROM _{name}_df")
    return c


# ---------------------------------------------------------------- REPORT giả (T9)
def fake_report_text() -> str:
    """REPORT.md giả: giữ đúng cấu trúc REPORT_TEMPLATE.md, thay mọi '…' bằng chữ giả trung tính."""
    text = TEMPLATE.read_text(encoding="utf-8")
    parts = text.split("…")
    out = parts[0]
    for i, rest in enumerate(parts[1:], start=1):
        out += f"Nội dung giả lập {i}" + rest
    # Câu hướng dẫn ở đầu template có nhắc dấu "…" trong ngoặc kép; giữ nó không còn ký tự '…'.
    return out


@pytest.fixture()
def fake_submission(tmp_path) -> Path:
    """Thư mục nộp bài giả trong tmp_path: REPORT.md + cam-ket-nhom.md + ban-do-vai-tro.md."""
    folder = tmp_path / "NhomGia"
    folder.mkdir()
    (folder / "REPORT.md").write_text(fake_report_text(), encoding="utf-8")
    (folder / "cam-ket-nhom.md").write_text("# Cam kết nhóm giả\n\nNội dung giả lập.\n", encoding="utf-8")
    (folder / "ban-do-vai-tro.md").write_text("# Bản đồ vai trò giả\n\nNội dung giả lập.\n", encoding="utf-8")
    return folder
