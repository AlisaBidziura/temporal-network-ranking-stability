from pathlib import Path
import gzip
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CANDIDATES = [
    ROOT / "soc-sign-bitcoinotc.csv.gz",
    ROOT / "soc-sign-bitcoinotc.csv",
]
COLUMNS = ["SOURCE", "TARGET", "RATING", "TIME"]


def main():
    path = next((p for p in CANDIDATES if p.exists()), None)
    if path is None:
        raise FileNotFoundError(
            "Dataset not found. Put soc-sign-bitcoinotc.csv.gz or "
            "soc-sign-bitcoinotc.csv in the data/ directory. See data/README.md."
        )

    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        df = pd.read_csv(stream, header=None, names=COLUMNS)

    df["TIME"] = pd.to_numeric(df["TIME"], errors="coerce")
    df["RATING"] = pd.to_numeric(df["RATING"], errors="coerce")
    df["datetime"] = pd.to_datetime(df["TIME"], unit="s", errors="coerce")

    print("=" * 68)
    print("BITCOIN OTC DATA CHECK")
    print("=" * 68)
    print(f"File: {path.name}")
    print(f"Rows: {len(df):,}")
    print(f"Unique nodes: {len(set(df.SOURCE.dropna()) | set(df.TARGET.dropna())):,}")
    print(f"Unique directed pairs: {df[['SOURCE', 'TARGET']].drop_duplicates().shape[0]:,}")
    print(f"Missing values:\n{df[COLUMNS].isna().sum().to_string()}")
    print(f"Rating range: {df.RATING.min()} to {df.RATING.max()}")
    print(f"Date range: {df.datetime.min()} — {df.datetime.max()}")
    print(f"Self-loops: {(df.SOURCE == df.TARGET).sum():,}")
    print(f"Duplicate rows: {df.duplicated(subset=COLUMNS).sum():,}")
    print(f"Chronologically sorted: {df.TIME.is_monotonic_increasing}")
    print("\nValidation completed.")


if __name__ == "__main__":
    main()
