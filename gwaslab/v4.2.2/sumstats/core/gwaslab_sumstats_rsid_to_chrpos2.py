#!/usr/bin/env python3
"""
GWASLab Sumstats Core: rsid_to_chrpos2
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
        description="Assign CHR and POS coordinates from rsIDs using HDF5 references in GWASLab.",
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
    reference = parser.add_mutually_exclusive_group(required=True)
    reference.add_argument(
        "--ref_vcf",
        type=str,
        help="VCF path whose directory contains pre-generated chromosome HDF5 lookup files."
    )
    reference.add_argument(
        "--ref_hdf5",
        type=str,
        help="Path to a pre-generated HDF5 lookup file or directory of chromosome lookup files."
    )
    parser.add_argument(
        "--build",
        type=str,
        default="99",
        help="Two-digit reference genome build identifier, such as 19 or 38; 99 means unknown."
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="Number of threads for parallel processing."
    )

    args = parser.parse_args()
    if len(args.build) != 2 or not args.build.isascii() or not args.build.isdecimal():
        parser.error("--build must be a two-digit genome build identifier.")
    if args.threads < 1:
        parser.error("--threads must be at least 1.")
    if args.ref_hdf5 and not Path(args.ref_hdf5).exists():
        parser.error(f"HDF5 reference not found: {args.ref_hdf5}")
    if args.ref_vcf and not Path(args.ref_vcf).parent.is_dir():
        parser.error(f"VCF reference directory not found: {Path(args.ref_vcf).parent}")

    mysumstats = load_sumstats(args)
    mysumstats.rsid_to_chrpos2(
        ref_rsid_to_chrpos_vcf=args.ref_vcf,
        ref_rsid_to_chrpos_hdf5=args.ref_hdf5,
        build=args.build,
        threads=args.threads
    )
    for fmt in args.out_fmts:
        save_sumstats(mysumstats, args.out_prefix, out_fmt=fmt)
    print(f"Successfully assigned coordinates from rsIDs and saved to {args.out_prefix}")


if __name__ == "__main__":
    main()
