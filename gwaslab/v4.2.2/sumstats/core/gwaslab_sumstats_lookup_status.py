#!/usr/bin/env python3
"""
GWASLab Sumstats Core: lookup_status
"""

import argparse
import importlib.util
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_COMMON_DIR = _SCRIPT_DIR / "common"
if not (_COMMON_DIR / "gwaslab_common.py").is_file():
    _COMMON_DIR = _SCRIPT_DIR.parents[1] / "common"
sys.path.insert(0, str(_COMMON_DIR))
_COMMON_SPEC = importlib.util.spec_from_file_location(
    "gwaslab_common", _COMMON_DIR / "gwaslab_common.py"
)
if _COMMON_SPEC is None or _COMMON_SPEC.loader is None:
    raise ImportError(f"Cannot load gwaslab_common from {_COMMON_DIR}")
_COMMON_MODULE = importlib.util.module_from_spec(_COMMON_SPEC)
_COMMON_SPEC.loader.exec_module(_COMMON_MODULE)
load_sumstats = _COMMON_MODULE.load_sumstats



def main():
    parser = argparse.ArgumentParser(
        description="Decode and analyze variant STATUS codes using GWASLab.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--sumstats_file",
        required=True,
        type=str,
        help="Path to the summary statistics file."
    )
    parser.add_argument(
        "--sumstats_file_fmt",
        required=True,
        type=str,
        choices=["pickle", "table"],
        help="Format of the summary statistics file."
    )
    parser.add_argument(
        "--sumstats_metadata_json",
        type=str,
        help="Sumstats metadata JSON file; required for table input."
    )
    parser.add_argument(
        "--out",
        required=True,
        type=str,
        help="Output TSV file path for status breakdown."
    )
    parser.add_argument(
        "--status_col",
        type=str,
        default="STATUS",
        help="Status column name."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        status_df = mysumstats.lookup_status(status=args.status_col)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        status_df.to_csv(args.out, sep="\t", index=True)
        print(f"Successfully decoded status codes to {args.out}")
    except Exception as e:
        print(f"Error in lookup_status: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
