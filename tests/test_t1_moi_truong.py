"""T1 · Môi trường: requirements.txt, lab.connect(), check_manifest()."""
from __future__ import annotations

import re

import pytest

from conftest import ASSIGN, REPO


def test_e101_requirements_o_goc_repo():
    req = REPO / "requirements.txt"
    assert req.exists(), "T1: thiếu requirements.txt ở gốc repo nhóm"
    names = {re.split(r"[<>=!~\[; ]", line.strip(), maxsplit=1)[0].lower()
             for line in req.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.strip().startswith("#")}
    for pkg in ("duckdb", "pandas", "matplotlib", "pytest"):
        assert pkg in names, f"requirements.txt thiếu {pkg}"
    assert names & {"jupyterlab", "jupyter", "nbclient", "nbconvert"}, "cần một gói chạy notebook (jupyterlab/nbconvert)"


def test_e102_paths_khong_tro_vao_assignment(lab):
    assert lab.ASSIGNMENT_DIR.resolve() == ASSIGN.resolve()
    out = lab.OUT_DIR.resolve()
    assert out == (REPO / "lab" / "out").resolve()
    assert ASSIGN.resolve() not in out.parents


def test_e103_connect_tao_du_view(con, labkit):
    views = {r[0] for r in con.sql("SELECT table_name FROM information_schema.tables").fetchall()}
    missing = set(labkit.TABLES) - views
    assert not missing, f"thiếu view: {missing}"
    n = con.sql("SELECT count(*) FROM revenue_txn").fetchall()[0][0]
    assert n > 0


def test_e104_connect_doc_lap_thu_muc_hien_hanh(lab, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    c = lab.connect(verbose=False)
    assert c.sql("SELECT count(*) FROM event_cards").fetchall()[0][0] > 0
    assert list(tmp_path.iterdir()) == [], "connect() không được ghi tệp vào thư mục hiện hành"


def test_e105_check_manifest_true(lab):
    assert lab.check_manifest() is True


def test_e106_connect_tu_choi_khi_manifest_khac(lab, monkeypatch):
    """Nếu dữ liệu lệch MANIFEST, connect() phải dừng (RuntimeError), không lặng lẽ chạy tiếp."""
    monkeypatch.setattr(lab, "check_manifest", lambda *a, **k: False)
    with pytest.raises(RuntimeError):
        lab.connect(verbose=False)
