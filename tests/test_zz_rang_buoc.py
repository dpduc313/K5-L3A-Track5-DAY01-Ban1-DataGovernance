"""Ràng buộc chung, chạy SAU CÙNG (tên tệp bắt đầu bằng zz):
- _assignment/ không đổi sau toàn bộ phiên test (so với ảnh chụp lúc pytest_sessionstart);
- labkit.check_manifest() vẫn True;
- lab/ và tools/ không chứa dữ liệu cá nhân thật dạng email/số điện thoại.
"""
from __future__ import annotations

import re

import pytest

from conftest import ASSIGN, REPO, snapshot_tree


def test_ez01_assignment_khong_doi(assign_snapshot_before):
    after = snapshot_tree(ASSIGN)
    added = sorted(set(after) - set(assign_snapshot_before))
    removed = sorted(set(assign_snapshot_before) - set(after))
    changed = sorted(k for k in set(after) & set(assign_snapshot_before) if after[k] != assign_snapshot_before[k])
    assert not (added or removed or changed), f"_assignment/ bị đổi: thêm={added} xoá={removed} sửa={changed}"


def test_ez02_check_manifest_van_true(labkit):
    assert labkit.check_manifest(verbose=False) is True


def test_ez03_khong_co_lab_out_trong_assignment():
    assert not (ASSIGN / "lab").exists() and not (ASSIGN / "out").exists()


@pytest.mark.parametrize("sub", ["lab", "tools"])
def test_ez04_khong_du_lieu_ca_nhan_that(sub):
    root = REPO / sub
    if not root.exists():
        pytest.skip(f"{sub}/ chưa có")
    email = re.compile(r"[\w.+-]+@(?!caseco\.example\b|x\.example\b)[\w-]+\.[\w.-]+")
    phone = re.compile(r"(?<!\d)(?:\+84|0)\d{9,10}(?!\d)")
    hits = []
    for p in root.rglob("*"):
        if p.suffix not in {".py", ".ipynb", ".md", ".txt"} or "__pycache__" in p.parts:
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        for rx in (email, phone):
            hits += [(p.relative_to(REPO).as_posix(), m.group(0)) for m in rx.finditer(t)]
    assert not hits, f"nghi dữ liệu cá nhân thật: {hits}"
