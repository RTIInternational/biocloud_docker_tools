#!/usr/bin/env python3
"""
GWASLab Sumstats Filter: filter_in & filter_out
"""

import argparse
import importlib.util
import json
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
        description="Filter in or filter out variants based on thresholds in GWASLab.",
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
        "--action",
        type=str,
        default="in",
        choices=["in", "out"],
        help="Whether to filter in (keep) or filter out (remove)."
    )
    parser.add_argument(
        "--lt_json",
        type=str,
        default="{}",
        help="JSON dict of {column: threshold} for lower bounds (< threshold)."
    )
    parser.add_argument(
        "--gt_json",
        type=str,
        default="{}",
        help="JSON dict of {column: threshold} for upper bounds (> threshold)."
    )
    parser.add_argument(
        "--eq_json",
        type=str,
        default="{}",
        help="JSON dict of {column: value} for equality checks (== value)."
    )

    args = parser.parse_args()

    lt = json.loads(args.lt_json)
    gt = json.loads(args.gt_json)
    eq = json.loads(args.eq_json)

    try:
        mysumstats = load_sumstats(args)
        if args.action == "in":
            mysumstats.filter_in(lt=lt, gt=gt, eq=eq, inplace=True)
        else:
            mysumstats.filter_out(lt=lt, gt=gt, eq=eq, inplace=True)
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully filtered {args.action} variants and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in filter_{args.action}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
