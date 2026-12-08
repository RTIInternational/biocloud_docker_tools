#!/usr/bin/env python3
"""
GWASLab Sumstats Fix: remove_dup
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
save_sumstats = _COMMON_MODULE.save_sumstats



def main():
    parser = argparse.ArgumentParser(
        description="Remove duplicate and multiallelic variants in GWASLab.",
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
        "--out_prefix",
        required=True,
        type=str,
        help="Output prefix for summary statistics."
    )
    parser.add_argument(
        "--out_fmts",
        nargs="+",
        type=str,
        default=["gwaslab"],
        help="Output format identifiers."
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="ds",
        help="Deduplication mode ('ds': by SNPID, 'dr': by rsID, 'dc': by CHR:POS:EA:NEA, 'm': multiallelic)."
    )
    parser.add_argument(
        "--keep",
        type=str,
        default="first",
        choices=["first", "last", "False"],
        help="Which record to retain."
    )
    parser.add_argument(
        "--keep_col",
        type=str,
        default=None,
        help="Column to sort by prior to deduplication (e.g. 'P')."
    )
    parser.add_argument(
        "--remove_na",
        action="store_true",
        default=False,
        help="Remove rows with missing values in key columns."
    )

    args = parser.parse_args()

    keep_val = False if args.keep == "False" else args.keep

    try:
        mysumstats = load_sumstats(args)
        mysumstats.remove_dup(
            mode=args.mode,
            keep=keep_val,
            keep_col=args.keep_col,
            remove_na=args.remove_na
        )
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully removed duplicates and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in remove_dup: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
