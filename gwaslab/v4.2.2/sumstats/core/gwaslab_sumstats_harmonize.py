#!/usr/bin/env python3
"""
GWASLab Sumstats Core: harmonize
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
        description="Run harmonize() standard reference-based harmonization pipeline in GWASLab.",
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
        "--ref_seq",
        type=str,
        default=None,
        help="Reference FASTA sequence for allele alignment."
    )
    parser.add_argument(
        "--ref_infer",
        type=str,
        default=None,
        help="Reference VCF for strand inference."
    )
    parser.add_argument(
        "--ref_rsid_tsv",
        type=str,
        default=None,
        help="Reference TSV for rsID assignment."
    )
    parser.add_argument(
        "--ref_rsid_vcf",
        type=str,
        default=None,
        help="Reference VCF for rsID assignment."
    )
    parser.add_argument(
        "--ref_alt_freq",
        type=str,
        default=None,
        help="ALT frequency field name in reference VCF INFO."
    )
    parser.add_argument(
        "--maf_threshold",
        type=float,
        default=0.4,
        help="MAF threshold for palindromic SNP strand inference."
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=1,
        help="Number of threads."
    )
    parser.add_argument(
        "--sweep_mode",
        action="store_true",
        default=False,
        help="Use sweep mode for large reference lookups."
    )

    args = parser.parse_args()

    try:
        mysumstats = load_sumstats(args)
        mysumstats.harmonize(
            ref_seq=args.ref_seq,
            ref_infer=args.ref_infer,
            ref_rsid_tsv=args.ref_rsid_tsv,
            ref_rsid_vcf=args.ref_rsid_vcf,
            ref_alt_freq=args.ref_alt_freq,
            maf_threshold=args.maf_threshold,
            threads=args.threads,
            sweep_mode=args.sweep_mode
        )
        for fmt in args.out_fmts:
            save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
        print(f"Successfully ran harmonize and saved to {args.out_prefix}")
    except Exception as e:
        print(f"Error in harmonize: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
