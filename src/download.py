"""Tải tệp số của Bosch trên máy chính qua Kaggle CLI."""

import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

COMPETITION = "bosch-production-line-performance"
CSV_NAME = "train_numeric.csv"


def download(output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / CSV_NAME
    if target.exists():
        return target

    # Tải và giải nén trong thư mục tạm để tránh để lại CSV dở dang.
    with TemporaryDirectory(dir=output_dir) as temporary:
        folder = Path(temporary)
        archive_name = f"{CSV_NAME}.zip"
        subprocess.run(
            ["kaggle", "competitions", "download", "-c", COMPETITION,
             "-f", archive_name, "-p", str(folder)],
            check=True,
        )
        with ZipFile(folder / archive_name) as archive:
            members = [
                item for item in archive.infolist()
                if not item.is_dir() and Path(item.filename).name == CSV_NAME
            ]
            if len(members) != 1:
                raise ValueError(f"Cần đúng một tệp {CSV_NAME} trong ZIP.")
            temporary_csv = folder / CSV_NAME
            with archive.open(members[0]) as source, temporary_csv.open("wb") as sink:
                shutil.copyfileobj(source, sink)
        temporary_csv.rename(target)
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("data/raw"))
    args = parser.parse_args()
    print(download(args.output_dir))


if __name__ == "__main__":
    main()
