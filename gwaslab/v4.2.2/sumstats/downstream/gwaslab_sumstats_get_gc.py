#!/usr/bin/env python3
"""
GWASLab Sumstats Downstream: get_gc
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
        description="Calculate the Genomic Inflation Factor (Lambda GC) in GWASLab.",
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
        "--mode",
        type=str,
        default="P",
        choices=["P", "MLOG10P", "Z", "CHISQ"],
        help="Input metric to use for calculation."
    )
    parser.add_argument(
        "--include_chrXYMT",
        action="store_true",
        default=False,
        help="Include sex/MT chromosomes."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        lambda_gc = mysumstats.get_gc(mode=args.mode, include_chrXYMT=args.include_chrXYMT)
        print(f"Genomic Inflation Factor (Lambda GC): {lambda_gc}")
    except Exception as e:
        print(f"Error in get_gc: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
