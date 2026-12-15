"""Lựa chọn cấu hình bằng Validation và chấm Test sau khi đóng băng mô hình."""
import json
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
import psutil
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import auc, average_precision_score, matthews_corrcoef, precision_recall_curve, roc_auc_score
from threadpoolctl import threadpool_limits

from src import isolation_forest, lof
from src.baseline import random_ranking
from src.evaluation import normal_sample
from src.study_data import materialize, metadata

BUDGETS = (5,10,20)  # Số phần nghìn.
LEVELS = (10,25,50,100)


def assess(labels,scores):
    y = np.asarray(labels,dtype=np.uint8)
    scores = np.asarray(scores)
    if scores.shape != y.shape or not np.isfinite(scores).all() or set(np.unique(y)) != {0,1}:
        raise ValueError("Nhãn hoặc điểm không hợp lệ")
    order = np.argsort(-scores,kind="stable")
    precision,recall,_ = precision_recall_curve(y,scores)
    common = dict(ap=average_precision_score(y,scores),pr_auc=auc(recall,precision),roc_auc=roc_auc_score(y,scores))
    rows = []
    for budget in BUDGETS:
        k = len(y)*budget//1000
        if k < 1:
            raise ValueError("Cần ít nhất 200 sản phẩm để đánh giá 0,5%")
        pred = np.zeros(len(y),dtype=bool)
        pred[order[:k]] = True
        hits = int(y[pred].sum())
        rows.append(dict(budget=budget/10,k=k,hits=hits,missed=int(y.sum())-hits,false_checks=k-hits,
                         precision=hits/k,recall=hits/y.sum(),mcc=matthews_corrcoef(y,pred),
                         lift=hits/k/y.mean(),expected_hits=k*y.mean(),**common))
    return rows


def label_rows(labels,percent,seed=42):
    defects = np.random.default_rng(seed).permutation(np.flatnonzero(labels==1))
    n = max(1,len(defects)*percent//100)
    return np.sort(np.r_[np.flatnonzero(labels==0),defects[:n]]), n


def predict(model,matrix):
    start = perf_counter()
    values = []
    for i in range(0,len(matrix),2048):
        block = matrix[i:i+2048]
        values.append(model.predict_proba(block)[:,1] if isinstance(model,RandomForestClassifier)
                      else -model.score_samples(block))
    return np.concatenate(values), perf_counter()-start


def train_models(data,prep,work):
    x = np.load(prep/"train.npy",mmap_mode="r")
    v = np.load(prep/"validation.npy",mmap_mode="r")
    y = metadata(data,"train").Response.to_numpy()
    val = metadata(data,"validation")
    vy = val.Response.to_numpy()
    trials, selected, budgets = [], {}, []
    def fit(name,model,features,labels,params):
        start = perf_counter()
        if labels is None:
            model.fit(features)
        else:
            model.fit(features,labels)
        seconds = perf_counter()-start
        values,infer = predict(model,v)
        rows = assess(vy,values)
        row = dict(model=name,params=json.dumps(params),fit_s=seconds,infer_s=infer,
                   rss_mib=psutil.Process().memory_info().rss/2**20,**rows[1])
        if labels is not None:
            fitted,_ = predict(model,features)
            row["train_ap"] = average_precision_score(labels,fitted)
        trials.append(row)
        return (row["precision"],row["ap"]),row,values,rows

    def keep(name,model,result):
        _,row,values,rows = result
        joblib.dump(model,work/(name+".joblib"),compress=1)
        selected[name] = row
        val[name] = values
        budgets.extend(dict(model=name,**r) for r in rows)

    with threadpool_limits(limits=1):
        for name,grid,limit in [("IF",isolation_forest.candidates(),16384),("LOF",lof.candidates(),2048)]:
            sample = normal_sample(x,y,limit)
            best = None
            for params,model in grid:
                result = fit(name,model,sample,None,params)
                if best is None or result[0] > best[0]:
                    best,chosen = result,model
            keep(name,chosen,best)
            print("Validation",name,best[1]["hits"],flush=True)
        # Chọn cấu hình tại mức nhãn nhỏ nhất; cố định cho mọi mức còn lại.
        rows,n = label_rows(y,10)
        grid = [dict(n_estimators=48,max_depth=10,min_samples_leaf=6,class_weight="balanced"),
                dict(n_estimators=72,max_depth=16,min_samples_leaf=3,class_weight="balanced_subsample")]
        best = None
        for params in grid:
            model = RandomForestClassifier(**params,n_jobs=1,random_state=42)
            result = fit("RF10",model,x[rows],y[rows],params)
            if best is None or result[0] > best[0]:
                best,chosen,chosen_params = result,model,params
        keep("RF10",chosen,best)
        selected["RF10"]["labels_used"] = n
        for level in LEVELS[1:]:
            name = f"RF{level}"
            rows,n = label_rows(y,level)
            model = RandomForestClassifier(**chosen_params,n_jobs=1,random_state=42)
            result = fit(name,model,x[rows],y[rows],chosen_params)
            keep(name,model,result)
            selected[name]["labels_used"] = n
            print("Validation",name,result[1]["hits"],flush=True)
        names = pd.read_csv(prep/"features.csv").feature
        pd.DataFrame(dict(feature=names,importance=model.feature_importances_)).sort_values(
            "importance",ascending=False).to_csv(work/"importance.csv",index=False)
    val["Random"],_ = random_ranking(len(val))
    budgets.extend(dict(model="Random",**r) for r in assess(vy,val.Random))
    pd.DataFrame(trials).to_csv(work/"trials.csv",index=False)
    pd.DataFrame(budgets).to_csv(work/"validation.csv",index=False)
    val.to_parquet(work/"validation_scores.parquet",index=False)
    (work/"lock.json").write_text(json.dumps(selected,indent=2),encoding="utf8")


def final_scores(data,prep,models,work):
    selected = json.loads((models/"lock.json").read_text())
    processor = joblib.load(prep/"processor.joblib")
    materialize(data,"test",processor,work)
    x = np.load(work/"test.npy",mmap_mode="r")
    scores = metadata(data,"test")
    scores["Random"],random_seconds = random_ranking(len(scores))
    rows = []
    with threadpool_limits(limits=1):
        for name in ["Random", *selected]:
            info = selected.get(name,{})
            seconds = random_seconds
            if name in selected:
                model = joblib.load(models/(name+".joblib"))
                scores[name],seconds = predict(model,x)
            rows.extend(dict(model=name,labels_used=info.get("labels_used",0),fit_s=info.get("fit_s",0),
                             infer_s=seconds,**r) for r in assess(scores.Response,scores[name]))
    pd.DataFrame(rows).to_csv(work/"budgets.csv",index=False)
    scores.to_parquet(work/"scores.parquet",index=False)
