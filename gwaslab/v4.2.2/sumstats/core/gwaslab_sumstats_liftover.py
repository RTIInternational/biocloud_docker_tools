#!/usr/bin/env python3
"""
GWASLab Sumstats Core: liftover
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
        description="Liftover variants to a new genome build using GWASLab.",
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
        "--to_build",
        required=True,
        type=str,
        help="Target genome build (e.g. '19', '38')."
    )
    parser.add_argument(
        "--from_build",
        type=str,
        default=None,
        help="Source genome build (e.g. '19', '38')."
    )
    parser.add_argument(
        "--chain_path",
        type=str,
        default=None,
        help="Direct path to UCSC chain file."
    )
    parser.add_argument(
        "--remove",
        action="store_true",
        default=True,
        help="Remove unmapped variants."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        mysumstats.liftover(
            to_build=args.to_build,
            from_build=args.from_build,
            chain_path=args.chain_path,
            remove=args.remove
        )
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully performed liftover to build {args.to_build} and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in liftover: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
