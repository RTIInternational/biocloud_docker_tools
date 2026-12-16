#!/usr/bin/env python3
"""
GWASLab Workflows: QC
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path
import gwaslab as gl
import pandas as pd
import pysam

_SCRIPT_DIR = Path(__file__).resolve().parent
_COMMON_DIR = _SCRIPT_DIR / "common"
if not (_COMMON_DIR / "gwaslab_common.py").is_file():
    _COMMON_DIR = _SCRIPT_DIR.parents[0] / "common"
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

def reconstruct_anchor_at_pos(row, fasta):
    chrom = f"chr{row['CHR']}"
    pos = int(row["POS"])
    anchor = fasta.fetch(chrom, pos - 1, pos).upper()  # 1-based POS -> 0-based [pos-1, pos)
    ea = anchor if row["EA"] == "-" else anchor + row["EA"]
    nea = anchor if row["NEA"] == "-" else anchor + row["NEA"]
    return ea, nea

def main():
    parser = argparse.ArgumentParser(
        description="Run QC workflow in GWASLab.",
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
        default="table",
        choices=["pickle", "table"],
        help="Format of the summary statistics file."
    )
    parser.add_argument(
        "--sumstats_metadata_json",
        required=False,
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
        "--reference_fasta",
        required=True,
        type=str,
        default=None,
        help="Reference FASTA file path for reference check and allele reconstruction (must be bgzipped)."
    )
    parser.add_argument(
        "--dbsnp_vcf",
        required=True,
        type=str,
        default=None,
        help="Reference RSID VCF file path for harmonization."
    )
    parser.add_argument(
        "--liftover_chain_file",
        type=str,
        default=None,
        help="Liftover chain file path for genome build conversion."
    )
    parser.add_argument(
        "--out_build",
        type=str,
        default="38",
        help="Output genome build for the output summary statistics."
    )
    parser.add_argument(
        "--out_fmt",
        type=str,
        default="gwaslab",
        choices=["pickle", "gsf"] + gl.get_formats_list(),
        help="Output format identifier."
    )
    parser.add_argument(
        "--out_cols",
        nargs="*",
        default = [],
        type=str,
        help="Space-separated list of output columns to include."
    )
    parser.add_argument(
        "--out_all_cols",
        action="store_true",
        default=False,
        help="Keep all columns from the input summary statistics file."
    )
    parser.add_argument(
        "--filter_no_rsid",
        action="store_true",
        default=False,
        help="Filter out rows with no RSID."
    )
    parser.add_argument(
        "--basic_check_remove",
        action="store_true",
        default=False,
        help="Remove bad quality variants during basic check."
    )
    parser.add_argument(
        "--basic_check_remove_dup",
        action="store_true",
        default=False,
        help="Remove duplicate variants during basic check."
    )
    parser.add_argument(
        "--basic_check_normalize",
        action="store_true",
        default=False,
        help="Normalize indel representations during basic check."
    )
    parser.add_argument(
        "--filter_palindromic",
        action="store_true",
        default=False,
        help="Filter palindromic SNPs."
    )
    parser.add_argument(
        "--check_ref_remove",
        action="store_true",
        default=False,
        help="Remove bad quality variants during reference check."
    )
    parser.add_argument(
        "--liftover_remove",
        action="store_true",
        default=False,
        help="Remove variants that fail liftover."
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="Number of threads to use."
    )
    parser.add_argument(
        "--formatbook_json",
        type=str,
        default="/data/inputs/formatbook.json",
        help="GWASLab format book JSON file path."
    )

    args = parser.parse_args()

    # Print args
    print("Arguments:")
    for arg, value in vars(args).items():
        print(f"  {arg}: {value}")
    
    try:
        # Load summary statistics
        mysumstats = load_sumstats(args)
        
        # Check if chain file is provided for liftover
        if mysumstats.build != args.out_build and not args.liftover_chain_file:
            raise ValueError("Chain file must be provided for liftover.")
        
        # Fill BETA from OR if OR is provided and BETA is missing
        cols = mysumstats.columns.tolist()
        if "OR" in cols and "BETA" not in cols:
            print("Filling BETA from OR.")
            mysumstats.fill_data(
                to_fill="BETA",
                overwrite=True,
                verbose=True
            )
        
        # Reconstruct anchor alleles at positions with missing EA or NEA
        if args.basic_check_normalize:
            print("Reconstructing anchor alleles at positions with missing EA or NEA.")
            mask = (mysumstats.data["EA"] == "-") | (mysumstats.data["NEA"] == "-")
            if mask.any():
                fasta = pysam.FastaFile(args.reference_fasta)
                reconstructed = mysumstats.data.loc[mask].apply(
                    reconstruct_anchor_at_pos, axis=1, result_type="expand", fasta=fasta
                )
                for index, column in enumerate(("EA", "NEA")):
                    alleles = mysumstats.data[column]
                    if isinstance(alleles.dtype, pd.CategoricalDtype):
                        new_categories = pd.Index(reconstructed[index].dropna().unique()).difference(
                            alleles.cat.categories, sort=False
                        )
                        if len(new_categories):
                            mysumstats.data[column] = alleles.cat.add_categories(new_categories)
                mysumstats.data.loc[mask, ["EA", "NEA"]] = reconstructed.values
                fasta.close()
        
        # Run basic quality checks
        print("Running basic quality checks.")
        mysumstats.basic_check(
            remove=args.basic_check_remove,
            remove_dup=args.basic_check_remove_dup,
            normalize=args.basic_check_normalize,
            threads=args.threads,
            verbose=True
        )
        mysumstats.data.reset_index(drop=True, inplace=True)
        
        # Filter palindromic SNPs
        if args.filter_palindromic:
            print("Filtering palindromic SNPs.")
            mysumstats.filter_palindromic(
                mode='out',
                verbose=True,
                inplace=True
            )
            mysumstats.data.reset_index(drop=True, inplace=True)
        
        # Check against ref genome
        print("Checking against reference genome.")
        mysumstats.check_ref(
            ref_seq=args.reference_fasta,
            remove=args.check_ref_remove,
            verbose=True
        )

        # Flip allele statistics
        print("Flipping allele statistics.")
        mysumstats.flip_allele_stats()
        
        # Reset index after flipping allele statistics to maintain consistency
        mysumstats.data.reset_index(drop=True, inplace=True)
        
        # Fix SNP IDs
        print("Fixing SNP IDs.")
        mysumstats.fix_id(
            fixid=True,
            forcefixid=True,
            overwrite=True,
            verbose=True
        )
        
        # Assign rsid to summary statistics
        print("Assigning rsid to summary statistics.")
        mysumstats.assign_rsid2(
            path=args.dbsnp_vcf,
            threads=args.threads,
            overwrite='all',
            verbose=True
        )
        
        # Liftover
        if (mysumstats.build != args.out_build):
            print("Performing liftover.")
            mysumstats.liftover(
                chain_path=args.liftover_chain_file,
                from_build=mysumstats.build,
                to_build=args.out_build,
                remove=args.liftover_remove,
                verbose=True
            )
        
        # Save summary JSON
        summary_path = args.out_prefix + ".summary.json"
        Path(summary_path).parent.mkdir(parents=True, exist_ok=True)
        with open(summary_path, "w") as summary_file:
            json.dump(mysumstats.summary(), summary_file, indent=2, default=str)
        
        # Save summary statistics
        out_cols = mysumstats.data.columns.tolist() if args.out_all_cols else args.out_cols
        save_sumstats(
            mysumstats,
            args.out_prefix,
            out_fmt=args.out_fmt,
            out_cols=out_cols,
            filter_no_rsid=args.filter_no_rsid,
            formatbook_path=args.formatbook_json
        )
        print(f"Successfully ran gSEM preprocessing and saved outputs with prefix {args.out_prefix}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
