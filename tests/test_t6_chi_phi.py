"""T6 · Chi phí Bước 4: cost_model, rework_cost_from_effort, worth_it.

Mọi con số trong test là GIẢ (1, 2, 10, 100...). Không có số nào của CaseCo.
"""
from __future__ import annotations

import csv
import inspect
import math
import re

import pytest

from conftest import ASSIGN, LAB_FILE

pd = pytest.importorskip("pandas")


def item(ten="muc gia", thap=1.0, cao=2.0, nguon="nguồn giả", gia_dinh=None):
    d = {"ten": ten, "thap": thap, "cao": cao}
    if nguon is not None:
        d["nguon"] = nguon
    if gia_dinh is not None:
        d["gia_dinh"] = gia_dinh
    return d


def params(**over):
    p = {
        "C_hong": [item("h1", 10, 20), item("h2", 1, 1, nguon=None, gia_dinh="giả định giả")],
        "C_lam_lai": [item("l1", 100, 300)],
        "C_co_hoi": [],
    }
    p.update(over)
    return p


# ------------------------------------------------------------------ cost_model
def test_e601_khong_co_tham_so_mac_dinh(lab):
    sig = inspect.signature(lab.cost_model)
    first = next(iter(sig.parameters.values()))
    assert first.default is inspect.Parameter.empty, "params phải do nhóm nhập, không mặc định"
    with pytest.raises(TypeError):
        lab.cost_model()


def test_e602_tinh_dung_can_duoi_can_tren(lab):
    r = lab.cost_model(params())
    assert tuple(r["C_hong"]) == (11, 21)
    assert tuple(r["C_lam_lai"]) == (100, 300)
    assert tuple(r["C_co_hoi"]) == (0, 0)
    assert tuple(r["C"]) == (111, 321)
    bang = r["bang"]
    assert isinstance(bang, pd.DataFrame)
    assert {"thanh_phan", "ten", "thap", "cao", "nguon", "gia_dinh"} <= set(bang.columns)
    assert len(bang) == 3


@pytest.mark.parametrize("bad_item", [
    item(nguon=None, gia_dinh=None),          # thiếu cả nguồn lẫn giả định
    item(nguon="", gia_dinh=None),
    item(nguon="   ", gia_dinh="  "),
])
def test_e603_loi_khi_thieu_nguon_va_gia_dinh(lab, bad_item):
    with pytest.raises(ValueError):
        lab.cost_model(params(C_lam_lai=[bad_item]))


@pytest.mark.parametrize("bad_item", [
    item(thap=None), item(cao=None), item(thap="abc"), item(thap=5, cao=1), item(thap=-1, cao=2),
    item(thap=float("nan")),
])
def test_e604_loi_khi_so_khong_hop_le(lab, bad_item):
    with pytest.raises(ValueError):
        lab.cost_model(params(C_hong=[bad_item]))


@pytest.mark.parametrize("drop", ["C_hong", "C_lam_lai", "C_co_hoi"])
def test_e605_loi_khi_thieu_thanh_phan(lab, drop):
    p = params()
    del p[drop]
    with pytest.raises(ValueError):
        lab.cost_model(p)


def test_e606_loi_khi_thanh_phan_la(lab):
    with pytest.raises(ValueError):
        lab.cost_model(params(C_khac=[item()]))


def test_e607_khong_sua_params(lab):
    p = params()
    snap = repr(p)
    lab.cost_model(p)
    assert repr(p) == snap


def test_e608_khong_ma_hoa_cung_so_lieu_casecho():
    """Mã nguồn lab không được chép cứng các con số trong cost_parameters.csv (≥ 10 000)."""
    if not LAB_FILE.exists():
        pytest.fail("T1: chưa có lab/ban1_lab.py", pytrace=False)
    src = LAB_FILE.read_text(encoding="utf-8").replace("_", "")
    nums = set()
    with open(ASSIGN / "data" / "params" / "cost_parameters.csv", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            for tok in re.findall(r"\d+", row["value"] or ""):
                if int(tok) >= 10_000:
                    nums.add(tok)
    found = [n for n in nums if re.search(rf"(?<!\d){n}(?!\d)", src)]
    assert not found, f"không chép cứng tham số chi phí vào code: {found}"


# ------------------------------------------------------------- rework_cost_from_effort
def fake_effort():
    return pd.DataFrame({
        "person_role": ["X-01", "X-02", "Y-01", "Z-01"],
        "team": ["Đội X", "Đội X", "Đội Y", "Đội Z"],
        "work_date": ["2099-01-01", "2099-01-02", "2099-01-01", None],
        "hours": [2, 3, 4, None],
        "activity": ["a", "b", "c", "d"],
        "source": ["log giả", "log giả", "log giả", "tự khai giả: 10%"],
    })


RATES = {"Đội X": {"gia_tri": 10, "nguon": "bảng lương giả"},
         "Đội Y": {"gia_tri": 100, "gia_dinh": "giả định giả"}}


def test_e611_tinh_gio_nhan_don_gia(lab):
    df = lab.rework_cost_from_effort(fake_effort(), RATES)
    assert {"person_role", "team", "hours", "don_gia_vnd_gio", "chi_phi_vnd", "ghi_chu"} <= set(df.columns)
    by = df.set_index("person_role")
    assert by.loc["X-01", "chi_phi_vnd"] == 20
    assert by.loc["X-02", "chi_phi_vnd"] == 30
    assert by.loc["Y-01", "chi_phi_vnd"] == 400
    # dòng không có giờ: không được tự coi là 0, phải để NaN và ghi chú cần giả định
    assert math.isnan(by.loc["Z-01", "chi_phi_vnd"])
    assert str(by.loc["Z-01", "ghi_chu"]).strip()
    assert df["chi_phi_vnd"].sum() == 450


def test_e612_loi_khi_thieu_don_gia_cho_doi_co_gio(lab):
    with pytest.raises(ValueError):
        lab.rework_cost_from_effort(fake_effort(), {"Đội X": RATES["Đội X"]})


def test_e613_loi_khi_don_gia_thieu_nguon(lab):
    rates = dict(RATES, **{"Đội Y": {"gia_tri": 100}})
    with pytest.raises(ValueError):
        lab.rework_cost_from_effort(fake_effort(), rates)


def test_e614_khong_mac_dinh_don_gia(lab):
    sig = inspect.signature(lab.rework_cost_from_effort)
    params_ = list(sig.parameters.values())
    assert len(params_) >= 2 and params_[1].default is inspect.Parameter.empty


def test_e615_chay_duoc_voi_bang_effort_that(lab, con):
    """Chỉ kiểm hành vi, không kiểm con số: thiếu đơn giá → ValueError."""
    effort = con.sql("SELECT * FROM effort").df()
    with pytest.raises(ValueError):
        lab.rework_cost_from_effort(effort, {})


# ------------------------------------------------------------------ worth_it
def test_e621_worth_it_so_sanh(lab):
    r = lab.worth_it(cost_per_run=2, runs=10, prob=0.5, damage=100)
    assert r["chi_phi_kiem_soat"] == 20
    assert r["rui_ro_ky_vong"] == pytest.approx(50)
    assert r["dang_lam"] is True
    r2 = lab.worth_it(cost_per_run=10, runs=10, prob=0.1, damage=100)
    assert r2["dang_lam"] is False


@pytest.mark.parametrize("kw", [dict(prob=1.5), dict(prob=-0.1), dict(runs=-1), dict(cost_per_run=-1),
                                dict(damage=-5), dict(prob=None)])
def test_e622_worth_it_loi_dau_vao(lab, kw):
    base = dict(cost_per_run=1, runs=1, prob=0.5, damage=10)
    base.update(kw)
    with pytest.raises((ValueError, TypeError)):
        lab.worth_it(**base)
