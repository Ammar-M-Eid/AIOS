"""Benchmark storage formats for a local numeric feature frame.

Requires pandas, numpy and pyarrow. Each format uses a temporary file.
Input is an existing Parquet or Feather file. Results describe this input
representation; run separately for each dtype policy and split.
"""
import argparse
import json
import statistics
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.feather as feather

FORMATS = [
    ("SF01", ".csv", "csv", None), ("SF02", ".csv.gz", "csv", "gzip"),
    ("SF03", ".parquet", "parquet", None), ("SF04", ".parquet", "parquet", "snappy"),
    ("SF05", ".parquet", "parquet", "zstd"), ("SF06", ".parquet", "parquet", "gzip"),
    ("SF07", ".feather", "feather", "uncompressed"), ("SF08", ".feather", "feather", "lz4"),
    ("SF09", ".feather", "feather", "zstd"), ("SF10", ".npz", "npz", None),
    ("SF11", ".npz", "npz", "zip"),
]


def write(df, path, kind, compression):
    if kind == "csv":
        df.to_csv(path, index=False, compression=compression)
    elif kind == "parquet":
        df.to_parquet(path, engine="pyarrow", compression=compression, index=False)
    elif kind == "feather":
        feather.write_feather(pa.Table.from_pandas(df, preserve_index=False),
                              path, compression=compression)
    else:
        arrays = {f"c{i}": df.iloc[:, i].to_numpy() for i in range(len(df.columns))}
        arrays["columns"] = np.asarray(df.columns, dtype=str)
        (np.savez_compressed if compression == "zip" else np.savez)(path, **arrays)


def read(path, kind, compression):
    if kind == "csv":
        return pd.read_csv(path, compression=compression, float_precision="round_trip")
    if kind == "parquet":
        return pd.read_parquet(path, engine="pyarrow")
    if kind == "feather":
        return feather.read_feather(path)
    with np.load(path, allow_pickle=False) as archive:
        columns = archive["columns"].tolist()
        return pd.DataFrame({c: archive[f"c{i}"] for i, c in enumerate(columns)})


def run(df, repeats=3):
    if not 1 <= repeats <= 10 or df.empty or not df.columns.is_unique:
        raise ValueError("Need nonempty unique columns and 1–10 repeats")
    if not all(isinstance(c, str) for c in df.columns):
        raise ValueError("Column names must be strings")
    if not all(pd.api.types.is_numeric_dtype(t) for t in df.dtypes):
        raise ValueError("Numeric columns required")
    results = []
    with tempfile.TemporaryDirectory(prefix="aios-format-") as d:
        for name, ext, kind, compression in FORMATS:
            path = Path(d) / (name + ext)
            writes, reads = [], []
            try:
                for _ in range(repeats):
                    t = time.perf_counter()
                    write(df, path, kind, compression)
                    writes.append(time.perf_counter() - t)
                    t = time.perf_counter()
                    restored = read(path, kind, compression)
                    reads.append(time.perf_counter() - t)
                same_shape = restored.shape == df.shape and list(restored.columns) == list(df.columns)
                try:
                    pd.testing.assert_frame_equal(df.reset_index(drop=True),
                                                  restored.reset_index(drop=True),
                                                  check_dtype=False, check_exact=True)
                    exact = True
                except AssertionError:
                    exact = False
                results.append({"format": name, "status": "PASS", "bytes": path.stat().st_size,
                                "median_write_ms": statistics.median(writes) * 1000,
                                "median_read_ms": statistics.median(reads) * 1000,
                                "shape_order_preserved": same_shape, "exact_values": exact,
                                "dtypes_preserved": same_shape and list(df.dtypes) == list(restored.dtypes)})
            except (ValueError, OSError, TypeError, NotImplementedError, pa.ArrowException) as exc:
                results.append({"format": name, "status": "FAIL", "error_type": type(exc).__name__})
    return {"rows": len(df), "features": len(df.columns), "repeats": repeats,
            "pandas": pd.__version__, "numpy": np.__version__, "pyarrow": pa.__version__,
            "results": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if args.input.suffix.lower() == ".parquet":
        frame = pd.read_parquet(args.input)
    elif args.input.suffix.lower() == ".feather":
        frame = pd.read_feather(args.input)
    else:
        parser.error("Use a local .parquet or .feather file")
    print(json.dumps(run(frame, args.repeats), indent=2))
