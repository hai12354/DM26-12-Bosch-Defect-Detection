"""Chạy pipeline Bosch tuần tự. Chỉ mở Test để chấm mô hình khi có --final."""
import argparse
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import traceback

ROOT=Path(__file__).resolve().parent
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"


class Log:
    def __init__(self,*streams):
        self.streams=streams
    def write(self,s):
        for stream in self.streams:
            stream.write(s)
            stream.flush()
        return len(s)
    def flush(self):
        for stream in self.streams:
            stream.flush()


def audit(raw,data,out):
    import numpy as np
    import pyarrow.parquet as pq
    from src.week1 import read_chunks,read_schema,stratified_assignment,verify_exports
    schema=read_schema(raw)
    blocks=list(read_chunks(raw,5000,{"Id":"int64","Response":"Int8"}))
    ids=np.concatenate([b.Id.to_numpy() for b in blocks])
    labels=np.concatenate([b.Response.to_numpy(dtype="int8") for b in blocks])
    if len(np.unique(ids))!=len(ids) or not np.isin(labels,[0,1]).all():
        raise ValueError("Id hoặc nhãn CSV sai")
    details=verify_exports(data,ids,labels,stratified_assignment(labels,42))
    for split in details["exports"]:
        with pq.ParquetFile(data/(split+".parquet")) as f:
            if f.schema_arrow.names!=list(schema):
                raise ValueError("Lược đồ Parquet khác nguồn")
    summary=json.loads((data/"summary.json").read_text())
    if summary["seed"]!=42 or summary["rows"]!=len(ids) or summary["labels"]!=np.bincount(labels).tolist():
        raise ValueError("Thống kê tuần 1 khác CSV")
    (out/"audit.json").write_text(json.dumps(details,indent=2),encoding="utf8")


def smoke(work):
    import numpy as np
    import pandas as pd
    from src.week1 import build_week1
    from src.experiment import development,final
    rng=np.random.default_rng(42)
    n=10500
    x=rng.normal(size=(n,24)).astype("float32")
    x[rng.random(x.shape)<.2]=np.nan
    frame=pd.DataFrame(x,columns=[f"L{i%2}_S{i//2}_F{i}" for i in range(24)])
    frame.insert(0,"Id",np.arange(n))
    frame["Response"]=(np.arange(n)%9==0).astype("int8")
    raw=work/"smoke.csv"
    frame.to_csv(raw,index=False)
    data=work/"splits"
    build_week1(raw,data,chunk_size=200)
    development(work/"study",data)
    final(work/"study",data)
    scores=pd.read_csv(work/"study/final/budgets.csv")
    assert len(scores)==21
    print("PASS · smoke trên dữ liệu nhân tạo, tách khỏi số liệu Bosch")


def verify_final(study, data):
    """Kiểm tra số đếm và mẫu hồ sơ từ kết quả đã khóa, không gọi lại mô hình."""
    import numpy as np
    import pandas as pd
    counts = json.loads((data/"summary.json").read_text(encoding="utf8"))["splits"]["test"]
    rows = pd.read_csv(study/"final/budgets.csv")
    expected = pd.MultiIndex.from_product(
        [["Random","IF","LOF","RF10","RF25","RF50","RF100"], [.5,1.,2.]]
    )
    actual = pd.MultiIndex.from_frame(rows[["model","budget"]])
    if not actual.is_unique or len(expected.difference(actual)) or len(actual) != len(expected):
        raise ValueError("Bảng Test thiếu hoặc lặp cấu hình/ngân sách")
    expected_k = np.floor(sum(counts)*rows.budget/100).astype(int)
    if not (rows.k.eq(expected_k) & (rows.hits+rows.false_checks).eq(rows.k)
            & (rows.hits+rows.missed).eq(counts[1])).all():
        raise ValueError("Số đếm ở ngân sách kiểm tra không khớp")
    cases = pd.read_csv(study/"final/cases.csv")
    if cases.Id.nunique()!=20 or cases.groupby("group").size().to_dict()!={"TP":5,"TN":5,"FP":5,"FN":5}:
        raise ValueError("Thiếu hồ sơ của một trong bốn nhóm")
    print("PASS · đối chiếu 21 dòng ngân sách và 20 Id trong bốn nhóm")


def run(args):
    import importlib.metadata as md
    from threadpoolctl import threadpool_limits
    from src.experiment import DATA,development,final
    from src.study_stage import stage
    from src.week1 import build_week1
    if sys.version_info[:2]!=(3,11):
        raise RuntimeError("Cần Python 3.11 trong dm12")
    print("Python",sys.version.split()[0], "| môi trường",Path(sys.prefix).name)
    print({p:md.version(p) for p in ("numpy","pandas","pyarrow","scikit-learn","nbclient","python-docx","python-pptx","reportlab")})
    # Mỗi lần chạy dùng một thư mục tạm mới cho pytest.
    with TemporaryDirectory() as tmp:
        tests=subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider","--basetemp",str(Path(tmp)/"tests")],
                             cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        print(tests.stdout.decode(errors="replace"))
        tests.check_returncode()
    with threadpool_limits(limits=1):
        if args.smoke:
            with TemporaryDirectory(dir=ROOT/"data/processed") as tmp:
                smoke(Path(tmp))
            return
        study=ROOT/"results"/args.run
        # Bản clone chỉ mang bảng nhỏ; tạo một lần chạy cục bộ riêng để tái lập mô hình.
        if (study/"prepare/manifest.json").is_file() and not (study/"prepare/processor.joblib").is_file():
            args.run += "_local"
            study=ROOT/"results"/args.run
            print("Bản bàn giao chỉ có bảng tổng hợp. Tái lập tại",args.run)
        raw=ROOT/"data/raw/train_numeric.csv"
        if not raw.is_file():
            raise FileNotFoundError("Thiếu data/raw/train_numeric.csv; chạy python -m src.download")
        if not DATA.exists():
            build_week1(raw,DATA)
        stage(study,"audit",{"csv":raw,"summary":DATA/"summary.json","audit_code":ROOT/"src/week1.py",
              **{s:DATA/(s+".parquet") for s in ("train","validation","test")}},lambda out:audit(raw,DATA,out))
        development(study)
        from src.label_sensitivity import sensitivity
        stage(study,"sensitivity",{"lock":study/"models/manifest.json","code":ROOT/"src/label_sensitivity.py"},
              lambda out:sensitivity(DATA,study,out))
        if not (study/"final").is_dir() and not args.final:
            print("NOT VERIFIED · Test chưa chấm trong lần chạy này. Dùng --final khi cấu hình đã khóa.")
            return
        final(study)
        verify_final(study, DATA)
        from src.study_visuals import figures
        from src.publication import documents
        stage(study,"figures",{"final":study/"final/manifest.json","mining":study/"mining/manifest.json",
              "code":ROOT/"src/study_visuals.py"},lambda out:figures(study,out))
        from src.notebook_review import notebook_stage
        notebook_stage(study)
        from docx import Document
        from pptx import Presentation
        from pypdf import PdfReader
        def publish(out):
            documents(study,DATA,out)
            pdf=PdfReader(out/"Bao_cao.pdf")
            if len(pdf.pages)!=20 or len(Presentation(out/"Thuyet_trinh.pptx").slides)!=12:
                raise ValueError("Sai số trang hoặc số slide")
            if len(Document(out/"Bao_cao.docx").tables)<6:
                raise ValueError("Thiếu bảng DOCX")
        package = "ban_nop" if args.run == "study" else args.run + "_ban_nop"
        # Giữ liên kết đến phiên bản notebook đã dùng lúc xuất báo cáo.
        publication_input = study/"notebooks_manifest.json"
        historical = study/"notebooks_at_publication.json"
        if (ROOT/"reports/final"/package/"manifest.json").exists() and historical.is_file():
            publication_input = historical
        stage(ROOT/"reports/final",package,{"results":publication_input,"sensitivity":study/"sensitivity/manifest.json","layout":ROOT/"src/publication.py",
              "text":ROOT/"src/report_content.py"},publish)


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--final",action="store_true")
    parser.add_argument("--run",default="study",help="Tên thư mục kết quả mới, mặc định study")
    args=parser.parse_args()
    if not args.run.isidentifier():
        parser.error("Tên lần chạy chỉ gồm chữ, số và dấu gạch dưới")
    logs=ROOT/"results/logs"
    logs.mkdir(parents=True,exist_ok=True)
    (ROOT/"data/processed").mkdir(parents=True,exist_ok=True)
    with (logs/(datetime.now().strftime("%Y%m%d_%H%M%S_%f")+".log")).open("x",encoding="utf8") as sink:
        with redirect_stdout(Log(sys.stdout,sink)),redirect_stderr(Log(sys.stderr,sink)):
            from threading import Event,Thread
            import psutil
            start=perf_counter()
            stop=Event()
            peak=[0]
            process=psutil.Process()
            def monitor():
                while not stop.is_set():
                    total=0
                    for child in [process,*process.children(recursive=True)]:
                        try:
                            total+=child.memory_info().rss
                        except (psutil.NoSuchProcess,psutil.AccessDenied):
                            continue
                    peak[0]=max(peak[0],total)
                    stop.wait(.25)
            thread=Thread(target=monitor,daemon=True)
            thread.start()
            try:
                run(args)
            except (FileNotFoundError,ModuleNotFoundError) as exc:
                print("BLOCKED ·",exc)
                sys.exit(2)
            except Exception:
                traceback.print_exc()
                print("FAIL · công đoạn phụ thuộc đã dừng")
                sys.exit(1)
            finally:
                stop.set()
                thread.join()
                print(f"RSS cộng tiến trình và tiến trình con, đỉnh quan sát {peak[0]/2**20:.1f} MiB.")
            print(f"PASS · hoàn tất phạm vi chạy sau {perf_counter()-start:.1f} giây")
