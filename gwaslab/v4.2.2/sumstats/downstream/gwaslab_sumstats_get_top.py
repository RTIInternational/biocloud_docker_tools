#!/usr/bin/env python3
"""
GWASLab Sumstats Downstream: get_top & get_novel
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
        description="Extract top variants by metric or novel variants against GWAS Catalog in GWASLab.",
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
        help="Output TSV file path."
    )
    parser.add_argument(
        "--by",
        type=str,
        default="DENSITY",
        help="Column name to maximize for 'top' action."
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=None,
        help="Significance threshold for 'top' action. Default is median of maximum values of each chromosome"
    )
    parser.add_argument(
        "--windowsizekb",
        type=int,
        default=500,
        help="Sliding window size in kilobases used to determine locus boundaries."
    )
    parser.add_argument(
        "--bwindowsizekb",
        type=int,
        default=100,
        help="Window size in kilobases for calculating density."
    )
    parser.add_argument(
        "--anno",
        action="store_true",
        default=False,
        help="Annotate top variants with nearest gene names."
    )
    
    args = parser.parse_args()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    try:
        mysumstats = load_sumstats(args)
        
        if args.by == "DENSITY" and "DENSITY" not in mysumstats.data.columns:
            mysumstats.get_density(windowsizekb=args.bwindowsizekb)

        df = mysumstats.get_top(
            by=args.by,
            threshold=args.threshold,
            windowsizekb=args.windowsizekb,
            bwindowsizekb=args.bwindowsizekb,
            anno=args.anno
        )

        if df is not None:
            df.to_csv(args.out, sep="\t", index=False)
            print(f"Successfully ran get_top and saved results to {args.out}")
        else:
            Path(args.out).touch()
    except Exception as e:
        print(f"Error in get_top: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
