#!/usr/bin/env python3
"""
GWASLab Sumstats Core: basic_check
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
        description="Run basic_check() all-in-one quality control pipeline in GWASLab.",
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
        help="Output prefix for sumstats and summary outputs."
    )
    parser.add_argument(
        "--out_fmts",
        nargs="+",
        type=str,
        default=["gwaslab"],
        help="Output format identifiers."
    )
    parser.add_argument(
        "--remove",
        action="store_true",
        default=False,
        help="Remove bad quality variants."
    )
    parser.add_argument(
        "--remove_dup",
        action="store_true",
        default=False,
        help="Remove duplicate variants."
    )
    parser.add_argument(
        "--no-normalize",
        action="store_false",
        help="Do not normalize indel representations."
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=1,
        help="Number of threads."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        mysumstats.basic_check(
            remove=args.remove,
            remove_dup=args.remove_dup,
            normalize=not args.no_normalize,
            threads=args.threads
        )
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        summary_path = args.out_prefix + ".summary.json"
        Path(summary_path).parent.mkdir(parents=True, exist_ok=True)
        with open(summary_path, "w") as summary_file:
            json.dump(mysumstats.summary(), summary_file, indent=2, default=str)
        print(f"Successfully ran basic_check and saved outputs with prefix {args.out_prefix}")
    except Exception as e:
        print(f"Error in basic_check: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
