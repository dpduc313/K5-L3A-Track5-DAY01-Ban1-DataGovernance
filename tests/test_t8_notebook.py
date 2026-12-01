"""T8 · Notebook nhóm lab/ban1_lab_mo_rong.ipynb.

Kiểm tĩnh (luôn chạy): tồn tại, đủ 4 bước + FAM, gọi ban1_lab, không có cụm từ kết luận, ô điền để trống.
Kiểm động (skip nếu thiếu nbformat/nbclient): execute từ đầu đến cuối.
Việc "notebook không nêu kết luận" vẫn cần kiểm tay (E8M1 trong .ai/02-evals.md).
"""
from __future__ import annotations

import json
import re

import pytest

from conftest import NOTEBOOK, REPO

# Cụm từ cho thấy notebook đang NÊU kết luận thay nhóm (heuristic; kiểm tay vẫn bắt buộc).
CONCLUSION = re.compile(
    r"nguyên nhân (gốc )?(là|do|chính)|root cause|kết luận:|lỗi (là|do) |quyết định bị thiếu là|"
    r"owner (là|nên là)|vai trò đúng|chịu trách nhiệm là|tổng chi phí là|thiệt hại là",
    re.I,
)


@pytest.fixture(scope="module")
def nb():
    if not NOTEBOOK.exists():
        pytest.fail("T8: chưa có lab/ban1_lab_mo_rong.ipynb", pytrace=False)
    return json.loads(NOTEBOOK.read_text(encoding="utf-8"))


TAG = "nhom-dien"  # ô dành cho nhóm tự điền: được loại khỏi kiểm "không kết luận"/"không chép số"


def _agent_cells(nb):
    return [c for c in nb["cells"] if TAG not in (c.get("metadata", {}).get("tags") or [])]


def _src(cell):
    s = cell.get("source", "")
    return "".join(s) if isinstance(s, list) else s


def test_e801_cau_truc_4_buoc(nb):
    md = "\n".join(_src(c) for c in nb["cells"] if c["cell_type"] == "markdown")
    for k in (1, 2, 3, 4):
        assert re.search(rf"Bước {k}\b", md), f"thiếu mục Bước {k}"
    assert re.search(r"Friday Afternoon|FAM", md), "thiếu mục mở rộng FAM"


def test_e802_goi_ban1_lab(nb):
    code = "\n".join(_src(c) for c in nb["cells"] if c["cell_type"] == "code")
    assert "ban1_lab" in code
    for fn in ("connect", "evidence_", "reconcile_dashboard_vs_gl", "timeline_template", "assets_template",
               "validate_roles", "cost_model", "worth_it", "fam_sample", "fam_score"):
        assert fn in code, f"notebook chưa gọi {fn}"


def test_e803_khong_co_cum_ket_luan(nb):
    hits = []
    for i, c in enumerate(_agent_cells(nb)):
        text = _src(c)
        for o in c.get("outputs", []) or []:
            text += "".join(o.get("text", "")) if isinstance(o.get("text"), (list, str)) else ""
        m = CONCLUSION.search(text)
        if m:
            hits.append((i, m.group(0)))
    assert not hits, f"notebook có câu dạng kết luận (agent không được nêu): {hits}"


def test_e804_khong_ghi_vao_assignment(nb):
    code = "\n".join(_src(c) for c in nb["cells"] if c["cell_type"] == "code")
    assert not re.search(r"to_csv\(\s*['\"][^'\"]*_assignment", code)
    assert "prepare_data.py --write" not in code and "write_manifest" not in code


def test_e806_o_nhom_dien_co_du(nb):
    tagged = [c for c in nb["cells"] if TAG in (c.get("metadata", {}).get("tags") or [])]
    assert len(tagged) >= 4, f"cần ≥ 4 ô gắn tag '{TAG}' (ít nhất một ô cho mỗi bước)"


def test_e807_khong_chep_so_lieu_va_dap_an_vao_o_cua_agent(nb):
    import csv

    from conftest import ASSIGN

    code = "\n".join(_src(c) for c in _agent_cells(nb) if c["cell_type"] == "code").replace("_", "")
    with open(ASSIGN / "data" / "params" / "cost_parameters.csv", encoding="utf-8") as fh:
        nums = {t for r in csv.DictReader(fh) for t in re.findall(r"\d+", r["value"] or "") if int(t) >= 10_000}
    with open(ASSIGN / "data" / "warehouse" / "ref_partners.csv", encoding="utf-8") as fh:
        codes = [r["partner_code"] for r in csv.DictReader(fh)]
    hits = [n for n in nums if re.search(rf"(?<!\d){n}(?!\d)", code)]
    hits += [c for c in codes if re.search(rf"\b{re.escape(c)}\b", code)]
    hits += re.findall(r"\b20\d\d-\d\d-\d\d\b", code)
    assert not hits, f"ô của agent không được chép cứng số chi phí/mã đối tác/ngày: {hits}"


def test_e805_execute_tu_dau_den_cuoi(nb, tmp_path):
    nbformat = pytest.importorskip("nbformat")
    nbclient = pytest.importorskip("nbclient")
    pytest.importorskip("ipykernel")
    node = nbformat.reads(json.dumps(nb), as_version=4)
    client = nbclient.NotebookClient(node, timeout=600, kernel_name="python3",
                                     resources={"metadata": {"path": str(REPO / "lab")}})
    client.execute()  # không lưu lại notebook đã chạy
