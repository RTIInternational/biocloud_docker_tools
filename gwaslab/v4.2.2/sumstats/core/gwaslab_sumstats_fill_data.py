#!/usr/bin/env python3
"""
GWASLab Sumstats Core: fill_data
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
        description="Fill missing statistical values (Z, P, MLOG10P, BETA, SE, OR, etc.) in GWASLab.",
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
        "--to_fill",
        nargs="+",
        default=["Z", "MLOG10P", "CHISQ"],
        help="Columns to derive/fill."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="Overwrite existing values in target columns."
    )
    parser.add_argument(
        "--extreme",
        action="store_true",
        default=False,
        help="Use extreme value calculations for extreme p-values."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        mysumstats.fill_data(
            to_fill=args.to_fill,
            overwrite=args.overwrite,
            extreme=args.extreme
        )
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully filled data columns {args.to_fill} and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in fill_data: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
