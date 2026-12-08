#!/usr/bin/env python3
"""
GWASLab Sumstats Filter: filter_snp, filter_indel, filter_palindromic, filter_hapmap3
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
        description="Filter summary statistics by variant category (SNP, Indel, Palindromic, HapMap3) in GWASLab.",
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
        "--filter_type",
        required=True,
        choices=["snp", "indel", "palindromic", "hapmap3"],
        help="Variant category filter type."
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="in",
        choices=["in", "out"],
        help="Filter direction ('in' to keep, 'out' to remove)."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        if args.filter_type == "snp":
            mysumstats.filter_snp(mode=args.mode, inplace=True)
        elif args.filter_type == "indel":
            mysumstats.filter_indel(mode=args.mode, inplace=True)
        elif args.filter_type == "palindromic":
            mysumstats.filter_palindromic(mode=args.mode, inplace=True)
        elif args.filter_type == "hapmap3":
            mysumstats.filter_hapmap3(inplace=True)
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully applied {args.filter_type} filter and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in filter_{args.filter_type}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
