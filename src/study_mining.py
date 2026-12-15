"""Thống kê Train, khai phá Apriori giới hạn ba trạm và đối chiếu hồ sơ Test."""
from itertools import combinations

import joblib
import numpy as np
import pandas as pd

from src.study_data import frames,metadata


def describe(data,processor,work):
    sensors = processor.route.sensors
    records = []
    for start in range(0,len(sensors),32):
        group = sensors[start:start+32]
        block = pd.concat(frames(data,"train",group),ignore_index=True)
        summary = block.describe().T
        iqr = summary["75%"]-summary["25%"]
        summary["outside_iqr"] = ((block.lt(summary["25%"]-1.5*iqr)) | (block.gt(summary["75%"]+1.5*iqr))).sum()
        summary["missing"] = 1-summary["count"]/len(block)
        records.append(summary)
    stats = pd.concat(records).rename_axis("feature")
    stats.to_csv(work/"descriptive.csv")
    cols = stats[stats["std"]>0].nsmallest(8,"missing").index.tolist()
    narrow = pd.concat(frames(data,"train",cols),ignore_index=True)
    narrow.corr(min_periods=30).to_csv(work/"correlation.csv")
    narrow.notna().astype("int32").T.dot(narrow.notna().astype("int32")).to_csv(work/"coobserved.csv")
    return stats


def bitset(mask):
    return int.from_bytes(np.packbits(mask,bitorder="little").tobytes(),"little")


def associations(flags,y,names):
    bits = [bitset(col) for col in flags.T]
    defect = bitset(y==1)
    n = len(y)
    rate = y.mean()
    minimum = max(10,int(np.ceil(.001*n)))
    frequent = {(): (1<<n)-1}
    rules = {}
    for size in range(1,4):
        level = {}
        for key in combinations(range(len(bits)),size):
            if any(sub not in frequent for sub in combinations(key,size-1)):
                continue
            match = frequent[key[:-1]] & bits[key[-1]]
            failures = (match & defect).bit_count()
            if failures < minimum:
                continue
            level[key] = match
            count = match.bit_count()
            conf = failures/count
            rules[key] = dict(stations=" + ".join(names[i] for i in key),antecedent=count,hits=failures,
                              support=failures/n,confidence=conf,lift=conf/rate,leverage=failures/n-count/n*rate)
        frequent = level
    chosen = []
    for key,r in rules.items():
        simpler = [rules[sub]["confidence"] for k in range(1,len(key)) for sub in combinations(key,k)]
        if r["antecedent"]>=100 and r["lift"]>1 and r["confidence"]>max([rate,*simpler])+.002:
            chosen.append((key,r))
    chosen.sort(key=lambda pair:(-pair[1]["lift"],-pair[1]["hits"],pair[0]))
    counts = [dict(min_support=s,frequent=sum(r["support"]>=s for r in rules.values()),
                   filtered=sum(r["support"]>=s for _,r in chosen)) for s in (.001,.002,.005)]
    return chosen[:15],counts


def investigate(data,prep,work):
    processor = joblib.load(prep/"processor.joblib")
    stats = describe(data,processor,work)
    names = pd.read_csv(prep/"features.csv").feature.to_list()
    stations = [x for x in names if x.endswith("_observed") and "_S" in x]
    index = [names.index(x) for x in stations]
    station_names = [x.removesuffix("_observed") for x in stations]
    arrays = {}
    for split in ("train","validation"):
        x = np.load(prep/(split+".npy"),mmap_mode="r")
        y = metadata(data,split).Response.to_numpy()
        flags = x[:,index].astype(bool)
        arrays[split] = (flags,y)
        table = pd.DataFrame(dict(station=station_names,observed=flags.sum(axis=0),hits=flags[y==1].sum(axis=0)))
        table["rate"] = table.hits/table.observed.clip(lower=1)
        table["features"] = [len(v) for v in processor.route.stations.values()]
        table["missing_cells"] = [stats.loc[[processor.route.sensors[i] for i in v],"missing"].mean()
                                  for v in processor.route.stations.values()] if split=="train" else np.nan
        table.to_csv(work/(split+"_stations.csv"),index=False)
        codes, inverse = np.unique(np.packbits(flags,axis=1),return_inverse=True,axis=0)
        count = np.bincount(inverse)
        hits = np.bincount(inverse,weights=y)
        routes = [" ".join(np.array(station_names)[r]) for r in np.unpackbits(codes,axis=1,count=len(stations)).astype(bool)]
        pd.DataFrame(dict(route=routes,count=count,hits=hits.astype(int),rate=hits/count)).sort_values("count",ascending=False).to_csv(work/(split+"_routes.csv"),index=False)
        if split=="train":
            products = pd.DataFrame({col:x[:,names.index(col)] for col in ("measurement_count","station_count","missing_fraction")})
            products["Response"] = y
            products.groupby("Response").describe().T.to_csv(work/"by_class.csv")
            for col in ("measurement_count","station_count"):
                products.groupby(["Response",col]).size().rename("products").to_csv(work/(col+".csv"))
    chosen,counts = associations(*arrays["train"],station_names)
    pd.DataFrame(counts).to_csv(work/"support_grid.csv",index=False)
    flags,y = arrays["validation"]
    result=[]
    for key,r in chosen:
        observed = flags[:,list(key)].all(axis=1)
        count = int(observed.sum())
        hits = int(y[observed].sum())
        conf = hits/count if count else 0
        result.append(dict(**r,val_n=count,val_hits=hits,val_conf=conf,val_support=hits/len(y),
                           val_lift=conf/y.mean(),val_leverage=hits/len(y)-observed.mean()*y.mean()))
    cols = ["stations","antecedent","hits","support","confidence","lift","leverage","val_n","val_hits","val_conf","val_support","val_lift","val_leverage"]
    pd.DataFrame(result,columns=cols).to_csv(work/"rules.csv",index=False)


def cases(data,prep,work):
    # Quy tắc chọn định trước: IF, ngân sách 1%; năm vị trí cách đều theo hạng trong mỗi nhóm.
    scores = pd.read_parquet(work/"scores.parquet")
    scores["rank"] = scores.IF.rank(ascending=False,method="first").astype(int)
    scores["pred"] = (scores["rank"]<=len(scores)//100).astype(int)
    selected=[]
    for _,g in scores.groupby(["Response","pred"]):
        g = g.sort_values("rank")
        selected.append(g.iloc[np.linspace(0,len(g)-1,min(5,len(g)),dtype=int)])
    rows = pd.concat(selected).set_index("Id")
    processor = joblib.load(prep/"processor.joblib")
    stats = pd.read_csv(prep.parent/"mining/descriptive.csv",index_col="feature")
    out=[]
    for block in frames(data,"test"):
        for _,r in block[block.Id.isin(rows.index)].iterrows():
            ident=int(r.Id)
            record=rows.loc[ident]
            observed=r[processor.route.sensors].dropna()
            stations=sorted({"_".join(k.split("_")[:2]) for k in observed.index})
            spread=stats["75%"]-stats["25%"]
            deviation=((observed-stats["50%"]).abs()/spread.where(spread>0)).dropna().nlargest(2)
            kind={(1,1):"TP",(0,1):"FP",(1,0):"FN",(0,0):"TN"}[int(record.Response),int(record.pred)]
            text={"TP":"Hồ sơ được ưu tiên và kiểm tra cuối xác nhận lỗi.","FP":"Hồ sơ hiếm có thể vẫn nằm trong biến thiên cho phép.",
                  "FN":"Có thể tín hiệu lỗi gần vùng sản phẩm đạt trong dữ liệu số.","TN":"Hồ sơ dưới ngưỡng ưu tiên và kết quả cuối là đạt."}[kind]
            out.append(dict(Id=ident,Response=int(record.Response),score=record.IF,rank=int(record["rank"]),pred=int(record.pred),
                            group=kind,lines=" ".join(sorted({s.split("_")[0] for s in stations})),stations=" ".join(stations),
                            route=" | ".join(stations),measurements=len(observed),missing=len(processor.route.sensors)-len(observed),
                            missing_fraction=1-len(observed)/len(processor.route.sensors),
                            signals=", ".join(f"{k}={observed[k]:.4g} (lệch {v:.2f} IQR)" for k,v in deviation.items()),
                            interpretation=text,limit="Trạm có số đo; chưa có hồ sơ nguyên nhân hoặc thứ tự thời gian."))
    pd.DataFrame(out).sort_values("rank").to_csv(work/"cases.csv",index=False)
