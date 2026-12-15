"""Các ràng buộc khoa học của thí nghiệm cuối kỳ."""
import numpy as np
import pandas as pd
import pytest
from src.study_data import MedianRoute
from src.study_mining import associations
from src.study_models import assess,label_rows
from src.study_stage import stage


def test_normal_median_and_presence(tmp_path):
    train = pd.DataFrame({"Id":range(21),"Response":[0]*20+[1],"L0_S0_F0":[1,2,900]+[np.nan]*17+[1000],
                          "L1_S1_F1":[np.nan]*20+[99]})
    train.to_parquet(tmp_path/"train.parquet")
    proc = MedianRoute().fit(tmp_path)
    assert proc.rows==20 and proc.medians.tolist()==[2]
    matrix,cols = proc.transform(train.tail(1).assign(L0_S0_F0=np.nan))
    assert cols[0]=="L0_S0_F0" and "Id" not in cols and "Response" not in cols
    assert matrix[0,0]==2 and matrix[0,cols.index("L1_observed")]==1
    assert matrix[0,cols.index("route_frequency")]==0


def test_nested_labels_and_budgets():
    y=np.repeat([0,1],[700,101])
    last=set()
    for level in [10,25,50,100]:
        idx,n=label_rows(y,level)
        assert last<=set(idx) and (y[idx]==0).sum()==700 and y[idx].sum()==n
        last=set(idx)
    rows=assess(y,np.ones(len(y)))
    assert [r["k"] for r in rows]==[4,8,16]
    assert all(r["hits"]==0 and r["missed"]==101 for r in rows)
    assert rows[0]["ap"]==pytest.approx(y.mean())


def test_apriori_counts():
    flags=np.zeros((1000,2),dtype=bool)
    flags[:200,0]=True
    flags[:200,1]=True
    y=np.zeros(1000,dtype=int)
    y[:50]=1
    chosen,counts=associations(flags,y,["S1","S2"])
    assert counts[0]["frequent"]==3
    assert len(chosen)==2
    r=chosen[0][1]
    assert r["confidence"]==.25 and r["support"]==.05 and r["lift"]==5


def test_reuse_and_preserve(tmp_path):
    src=tmp_path/"input"
    src.write_text("one")
    def make(work):
        (work/"result").write_text("ok")
    saved=stage(tmp_path,"output",{"source":src},make)
    assert stage(tmp_path,"output",{"source":src},lambda _:pytest.fail())==saved
    src.write_text("two")
    with pytest.raises(ValueError):
        stage(tmp_path,"output",{"source":src},make)
    assert (saved/"result").read_text()=="ok"
