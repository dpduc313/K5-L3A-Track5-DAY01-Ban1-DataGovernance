"""T9 · tools/check_report.py: lint hình thức bài nộp. Chỉ báo cáo, không sửa tệp, không chấm nội dung.

Chỉ dùng REPORT.md GIẢ trong tmp_path, dựng từ _assignment/REPORT_TEMPLATE.md (không đọc capstone/Ban1).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

import pytest

from conftest import CHECK_REPORT, snapshot_tree


def errors(issues):
    return [i for i in issues if i["muc_do"] == "LOI"]


def warnings(issues):
    return [i for i in issues if i["muc_do"] == "CANH_BAO"]


def edit_report(folder, fn):
    p = folder / "REPORT.md"
    p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8")


def replace_nth_row_cell(text, row_prefix, col, value, nth=0):
    """Thay ô thứ ``col`` (0 = cột đầu) của dòng bảng thứ ``nth`` bắt đầu bằng ``row_prefix``."""
    lines = text.split("\n")
    hits = [i for i, l in enumerate(lines) if l.startswith(row_prefix)]
    i = hits[nth]
    cells = lines[i].split("|")
    cells[col + 1] = f" {value} "
    lines[i] = "|".join(cells)
    return "\n".join(lines)


@pytest.fixture()
def run_check(check_report_mod):
    """Chạy check_report và khẳng định thư mục đầu vào không đổi (hash trước/sau, không thêm tệp)."""
    def _run(folder):
        before = snapshot_tree(folder)
        issues = check_report_mod.check_report(folder)
        assert snapshot_tree(folder) == before, "check_report không được sửa/tạo tệp trong thư mục nộp"
        assert isinstance(issues, list)
        for i in issues:
            assert {"muc_do", "tep", "thong_diep"} <= set(i)
            assert i["muc_do"] in {"LOI", "CANH_BAO"}
        return issues
    return _run


def test_e901_bai_gia_day_du_khong_loi(run_check, fake_submission):
    assert errors(run_check(fake_submission)) == []


def test_e902_thieu_tep(run_check, fake_submission):
    (fake_submission / "cam-ket-nhom.md").unlink()
    assert errors(run_check(fake_submission))


def test_e903_con_dau_ba_cham(run_check, fake_submission):
    edit_report(fake_submission, lambda t: t.replace("Nội dung giả lập 5", "…", 1))
    assert errors(run_check(fake_submission))


def test_e904_phan_a_thieu_dong(run_check, fake_submission):
    edit_report(fake_submission, lambda t: re.sub(r"^\| 6 \|.*\n", "", t, count=1, flags=re.M))
    assert errors(run_check(fake_submission))


def test_e905_phan_a_bang_chung_trong(run_check, fake_submission):
    edit_report(fake_submission, lambda t: replace_nth_row_cell(t, "| 4 |", 3, ""))
    assert errors(run_check(fake_submission))


def test_e906_chi_co_hai_the(run_check, fake_submission):
    edit_report(fake_submission, lambda t: re.sub(r"### Thẻ 3\n.*?(?=\n## )", "", t, count=1, flags=re.S))
    assert errors(run_check(fake_submission))


def test_e907_the_co_muc_trong(run_check, fake_submission):
    edit_report(fake_submission, lambda t: replace_nth_row_cell(t, "| Ngưỡng hoặc điều kiện |", 1, "", nth=1))
    assert errors(run_check(fake_submission))


def test_e908_the_thieu_muc(run_check, fake_submission):
    edit_report(fake_submission, lambda t: re.sub(r"^\| Tự động thế nào \|.*\n", "", t, count=1, flags=re.M))
    assert errors(run_check(fake_submission))


@pytest.mark.parametrize("signer", ["IT", "Phòng IT", "phòng Gamma", "Khối Delta", "Ban Epsilon",
                                    "Đội Zeta", "cả nhóm", "Chức danh A, Chức danh B",
                                    "Chức danh A và Chức danh B"])
def test_e909_nguoi_ky_khong_hop_le(run_check, fake_submission, signer):
    edit_report(fake_submission, lambda t: replace_nth_row_cell(t, "| Người ký", 1, signer, nth=2))
    errs = errors(run_check(fake_submission))
    assert errs, f"phải báo lỗi Người ký = {signer!r}"


@pytest.mark.parametrize("phrase", ["nâng cao nhận thức", "Chú ý hơn"])
def test_e910_canh_bao_cum_mo_ho(run_check, fake_submission, phrase):
    edit_report(fake_submission, lambda t: replace_nth_row_cell(t, "| Tên kiểm soát |", 1, f"Kiểm soát giả: {phrase}"))
    issues = run_check(fake_submission)
    assert any(phrase.lower() in i["thong_diep"].lower() or "nhận thức" in i["thong_diep"].lower()
               or "chú ý" in i["thong_diep"].lower() for i in issues)


def test_e911_goi_labkit_check_submission(check_report_mod, fake_submission, monkeypatch, labkit):
    called = {}
    real = labkit.check_submission

    def spy(folder):
        called["folder"] = str(folder)
        return real(folder)

    monkeypatch.setattr(labkit, "check_submission", spy)
    if hasattr(check_report_mod, "check_submission"):
        monkeypatch.setattr(check_report_mod, "check_submission", spy)
    if hasattr(check_report_mod, "L"):
        monkeypatch.setattr(check_report_mod.L, "check_submission", spy)
    check_report_mod.check_report(fake_submission)
    assert called, "check_report phải gọi labkit.check_submission"


def _cli(folder):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, str(CHECK_REPORT), str(folder)], capture_output=True,
                          text=True, encoding="utf-8", env=env, timeout=120)


def test_e912_cli_exit_code(check_report_mod, fake_submission):
    before = snapshot_tree(fake_submission)
    ok = _cli(fake_submission)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    edit_report(fake_submission, lambda t: t.replace("Nội dung giả lập 5", "…", 1))
    mid = snapshot_tree(fake_submission)
    bad = _cli(fake_submission)
    assert bad.returncode == 1, bad.stdout + bad.stderr
    assert snapshot_tree(fake_submission) == mid
    assert set(before) == set(mid)


def test_e913_cli_thu_muc_khong_ton_tai(check_report_mod, tmp_path):
    r = _cli(tmp_path / "khong_co")
    assert r.returncode != 0
