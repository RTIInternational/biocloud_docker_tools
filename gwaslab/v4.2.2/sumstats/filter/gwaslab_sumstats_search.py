#!/usr/bin/env python3
"""
GWASLab Sumstats Filter: search, random_variants, filter_flanking, get_proxy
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
        description="Search variants, extract flanking windows, subsample, or find LD proxies in GWASLab.",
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
        required=True,
        choices=["search", "flanking", "random", "proxy"],
        help="Operation to perform."
    )
    parser.add_argument(
        "--snplist",
        nargs="+",
        default=None,
        help="List of variant IDs to search or proxy."
    )
    parser.add_argument(
        "--windowsizekb",
        type=int,
        default=500,
        help="Flanking window size in kb."
    )
    parser.add_argument(
        "--n_variants",
        type=int,
        default=100,
        help="Number of variants to subsample for 'random'."
    )
    parser.add_argument(
        "--vcf_path",
        type=str,
        default=None,
        help="Path to reference VCF for LD proxies."
    )
    parser.add_argument(
        "--ld_threshold",
        type=float,
        default=0.8,
        help="LD r^2 threshold for proxies."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        if args.action == "search":
            mysumstats.search(snplist=args.snplist, inplace=True)
        elif args.action == "flanking":
            mysumstats.filter_flanking(snpid=args.snplist[0] if args.snplist else None, windowsizekb=args.windowsizekb, inplace=True)
        elif args.action == "random":
            mysumstats.random_variants(n=args.n_variants, inplace=True)
        elif args.action == "proxy":
            proxies = mysumstats.get_proxy(snplist=args.snplist, vcf_path=args.vcf_path, ld_threshold=args.ld_threshold)
            Path(args.out_prefix).parent.mkdir(parents=True, exist_ok=True)
            proxies.to_csv(args.out_prefix, sep="\t", index=False)
            print(f"Successfully generated proxies and saved to {args.out_prefix}")
            return
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully performed {args.action} and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in {args.action}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
