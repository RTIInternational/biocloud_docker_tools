#!/usr/bin/env python3
"""
GWASLab Reference: process_vcf_to_hfd5
Convert an indexed VCF file to chromosome-specific HDF5 files using GWASLab.
"""

import argparse
import json
import sys
from pathlib import Path

import gwaslab as gl


def main():
    parser = argparse.ArgumentParser(
        description="Convert an indexed VCF file to chromosome-specific HDF5 files using GWASLab.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--vcf",
        required=True,
        type=str,
        help="Path to the indexed VCF/BCF file (.tbi or .csi index required)."
    )
    parser.add_argument(
        "--directory",
        type=str,
        default=None,
        help="Output directory for the chromosome-specific HDF5 files."
    )
    parser.add_argument(
        "--chr_dict_json",
        type=str,
        default=None,
        help="Optional JSON file containing a mapping from VCF chromosome names to standard chromosome names."
    )
    parser.add_argument(
        "--complevel",
        type=int,
        default=3,
        help="HDF5 compression level (0-9)."
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=1,
        help="Number of threads for chromosome processing."
    )
    parser.add_argument(
        "--chr_list",
        nargs="+",
        default=None,
        help="Optional chromosome list to process; defaults to chromosomes 1-25."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
        help="Overwrite existing chromosome HDF5 files."
    )
    parser.add_argument(
        "--quiet",
        action="store_false",
        dest="verbose",
        default=True,
        help="Suppress verbose GWASLab output."
    )

    args = parser.parse_args()

    try:
        chr_dict = None
        if args.chr_dict_json:
            with open(args.chr_dict_json) as mapping_file:
                chr_dict = json.load(mapping_file)
            if not isinstance(chr_dict, dict):
                raise ValueError("--chr_dict_json must contain a JSON object.")

        if args.directory:
            Path(args.directory).mkdir(parents=True, exist_ok=True)

        output_dir = gl.process_vcf_to_hfd5(
            vcf=args.vcf,
            directory=args.directory,
            chr_dict=chr_dict,
            complevel=args.complevel,
            threads=args.threads,
            chr_list=args.chr_list,
            overwrite=args.overwrite,
            verbose=args.verbose
        )
        print(f"Successfully processed VCF to HDF5 files in: {output_dir}")
    except Exception as e:
        print(f"Error in process_vcf_to_hfd5: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
