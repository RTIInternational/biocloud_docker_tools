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
        "--known",
        type=str,
        default=None,
        help="Path to file containing known variants with CHR/POS columns."
    )
    parser.add_argument(
        "--efo",
        nargs="*",
        type=str,
        default=[],
        help="EFO ID(s), MONDO ID(s), or trait name(s) for querying GWAS Catalog. A list may mix formats, e.g. efo=['coffee consumption', 'MONDO_0004247', 'EFO_0004330']."
    )
    parser.add_argument(
        "--only_novel",
        action="store_true",
        default=False,
        help="Return only novel variants."
    )
    parser.add_argument(
        "--if_get_lead",
        action="store_true",
        default=False,
        help="First extract lead variants using getsig."
    )
    parser.add_argument(
        "--windowsizekb",
        type=int,
        default=500,
        help="Window size (kb) for lead variant identification."
    )
    parser.add_argument(
        "--windowsizekb_for_novel",
        type=int,
        default=1000,
        help="Distance threshold (kb) to define novelty."
    )
    parser.add_argument(
        "--show_child_traits",
        action="store_true",
        default=False,
        help="Include child traits in GWAS Catalog results when querying by EFO."
    )

    args = parser.parse_args()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    try:
        mysumstats = load_sumstats(args)
        df = mysumstats.get_novel(
            known=args.known,
            efo=args.efo,
            only_novel=args.only_novel,
            if_get_lead=args.if_get_lead,
            windowsizekb=args.windowsizekb,
            windowsizekb_for_novel=args.windowsizekb_for_novel,
            show_child_traits=args.show_child_traits
        )

        if df is not None:
            df.to_csv(args.out, sep="\t", index=False)
            print(f"Successfully ran get_novel and saved results to {args.out}")
        else:
            Path(args.out).touch()
    except Exception as e:
        print(f"Error in get_novel: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
