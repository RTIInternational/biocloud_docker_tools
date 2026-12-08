#!/usr/bin/env python3
"""
GWASLab Sumstats Downstream: get_lead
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
        description="Extract lead variants by P-value using sliding window approach in GWASLab.",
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
        help="Output TSV file path for lead variants table."
    )
    parser.add_argument(
        "--windowsizekb",
        type=int,
        default=500,
        help="Window size in kb for lead variant extraction."
    )
    parser.add_argument(
        "--sig_level",
        type=float,
        default=5e-8,
        help="Significance threshold for lead variants."
    )
    parser.add_argument(
        "--anno",
        action="store_true",
        default=False,
        help="Annotate lead variants with nearest gene names."
    )
    parser.add_argument(
        "--source",
        type=str,
        default="ensembl",
        help="Source for gene annotation of lead variants."
    )
    parser.add_argument(
        "--gtf_path",
        type=str,
        default=None,
        help="Path to custom GTF file for gene annotation of lead variants. Overrides --source."
    )
    parser.add_argument(
        "--build",
        type=str,
        default="19",
        help="Reference genome build for identifying novel lead variants."
    )
    parser.add_argument(
        "--wc_correction",
        action="store_true",
        default=False,
        help="Apply Winner's Curse correction to effect sizes."
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Print logs."
    )
    parser.add_argument(
        "--gls",
        action="store_true",
        default=False,
        help="Return a new gl.Sumstats Object instead of pandas DataFrame."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        lead_df = mysumstats.get_lead(
            windowsizekb=args.windowsizekb,
            sig_level=args.sig_level,
            anno=args.anno,
            wc_correction=args.wc_correction
        )
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        if lead_df is not None:
            lead_df.to_csv(args.out, sep="\t", index=False)
            print(f"Extracted {len(lead_df)} lead variants to {args.out}")
        else:
            print("No significant lead variants identified.", file=sys.stderr)
            Path(args.out).touch()
    except Exception as e:
        print(f"Error in get_lead: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
