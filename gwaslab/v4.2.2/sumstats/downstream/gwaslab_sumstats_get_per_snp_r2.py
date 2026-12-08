#!/usr/bin/env python3
"""
GWASLab Sumstats Downstream: get_per_snp_r2 & get_ess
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
        description="Calculate per-SNP heritability (SNPR2), F-statistics, or effective sample size (N_EFF) in GWASLab.",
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
        default="r2",
        choices=["r2", "ess"],
        help="Calculation to perform ('r2' for SNPR2/F, 'ess' for effective sample size)."
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="q",
        choices=["q", "b"],
        help="Trait mode ('q' for quantitative, 'b' for binary)."
    )
    parser.add_argument(
        "--vary",
        default=1.0,
        help="Variance of phenotype Y or 'se'."
    )
    parser.add_argument(
        "--prevalence",
        type=float,
        default=None,
        help="Disease prevalence for binary traits."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        if args.action == "r2":
            mysumstats.get_per_snp_r2(mode=args.mode, vary=args.vary, prevalence=args.prevalence)
        elif args.action == "ess":
            mysumstats.get_ess()
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully calculated {args.action} and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in {args.action}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
