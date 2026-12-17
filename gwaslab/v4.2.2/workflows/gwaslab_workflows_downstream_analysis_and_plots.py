#!/usr/bin/env python3
"""
GWASLab Workflows: Downstream Analysis and Plots
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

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

def main():
    parser = argparse.ArgumentParser(
        description="Run downstream analysis and plots workflow in GWASLab.",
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
        "--gtf",
        type=str,
        required=True,
        help="Path to the GTF file for annotation."
    )
    parser.add_argument(
        "--pop_ref_vcf",
        type=str,
        required=True,
        help="Path to the reference VCF file."
    )
    parser.add_argument(
        "--dbsnp_vcf",
        type=str,
        required=True,
        help="Path to the dbSNP VCF file."
    )
    parser.add_argument(
        "--build",
        type=str,
        default="19",
        choices=["19", "38"],
        help="Reference genome build."
    )
    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="Number of threads for assigning rsIDs."
    )
    parser.add_argument(
        "--lead_variants",
        action="store_true",
        help="Extract lead variants."
    )
    parser.add_argument(
        "--lead_variants_kwargs_json",
        type=str,
        help="JSON file containing keyword arguments for lead variant extraction."
    )
    parser.add_argument(
        "--top_variants",
        action="store_true",
        help="Extract top variants."
    )
    parser.add_argument(
        "--top_variants_kwargs_json",
        type=str,
        help="JSON file containing keyword arguments for top variant extraction."
    )
    parser.add_argument(
        "--manhattan",
        action="store_true",
        help="Generate Manhattan plot."
    )
    parser.add_argument(
        "--manhattan_kwargs_json",
        type=str,
        help="JSON file containing keyword arguments for Manhattan plot."
    )
    parser.add_argument(
        "--qq",
        action="store_true",
        help="Generate QQ plot."
    )
    parser.add_argument(
        "--qq_kwargs_json",
        type=str,
        help="JSON file containing keyword arguments for QQ plot."
    )
    parser.add_argument(
        "--regional",
        action="store_true",
        help="Generate regional plot."
    )
    parser.add_argument(
        "--regional_kwargs_json",
        type=str,
        help="JSON file containing keyword arguments for regional plots."
    )
    parser.add_argument(
        "--brisbane",
        action="store_true",
        help="Generate Brisbane plot."
    )
    parser.add_argument(
        "--brisbane_kwargs_json",
        type=str,
        help="JSON file containing keyword arguments for Brisbane plot."
    )

    args = parser.parse_args()

    # Print args
    print("Arguments:")
    for arg, value in vars(args).items():
        print(f"  {arg}: {value}")

    required_kwargs = {
        "lead_variants": args.lead_variants_kwargs_json,
        "top_variants": args.top_variants_kwargs_json,
        "manhattan": args.manhattan_kwargs_json,
        "qq": args.qq_kwargs_json,
        "regional": args.regional_kwargs_json,
        "brisbane": args.brisbane_kwargs_json,
    }
    missing_kwargs = [name for name, path in required_kwargs.items() if getattr(args, name) and not path]
    if missing_kwargs:
        parser.error("kwargs JSON is required when enabled: " + ", ".join(missing_kwargs))
    if args.regional and not args.lead_variants:
        parser.error("--regional requires --lead_variants")

    Path(args.out_prefix).parent.mkdir(parents=True, exist_ok=True)
    lead_df = None

    # Load summary statistics
    try:
        mysumstats = load_sumstats(args)
    except Exception as e:
        print(f"Error loading summary statistics: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Fix SNPID
    print("Fixing SNPID in summary statistics.")
    mysumstats.fix_id(
        fixid=True,
        forcefixid=True,
        overwrite=True,
        verbose=True
    )

    # Assign rsID column if not present
    print("Assigning rsid to summary statistics.")
    mysumstats.assign_rsid2(
        path=args.dbsnp_vcf,
        threads=args.threads,
        overwrite='all',
        verbose=True
    )
    
    # 
    # Get lead variants
    if args.lead_variants:
        print("Getting lead variants.")
        try:
            lead_variants_kwargs = json.load(open(args.lead_variants_kwargs_json))
            lead_variants_kwargs["build"] = args.build
            lead_variants_kwargs["gtf_path"] = args.gtf
            lead_df = mysumstats.get_lead(
                **lead_variants_kwargs
            )
            Path(args.out_prefix).parent.mkdir(parents=True, exist_ok=True)
            if lead_df is not None:
                lead_df.to_csv(f"{args.out_prefix}_lead_variants.tsv", sep="\t", index=False)
                print(f"Extracted {len(lead_df)} lead variants to {args.out_prefix}_lead_variants.tsv")
            else:
                print("No significant lead variants identified.", file=sys.stderr)
                Path(f"{args.out_prefix}_lead_variants.tsv").touch()
        except Exception as e:
            print(f"Error getting lead variants: {e}", file=sys.stderr)
            sys.exit(1)
        
    # Get top variants based on density
    if args.top_variants:
        print("Getting top variants.")
        try:
            top_variants_kwargs = json.load(open(args.top_variants_kwargs_json))
            top_variants_kwargs["build"] = args.build
            top_variants_kwargs["gtf_path"] = args.gtf
            if top_variants_kwargs["by"] == "DENSITY" and "DENSITY" not in mysumstats.data.columns:
                mysumstats.get_density(windowsizekb=top_variants_kwargs["bwindowsizekb"])
            top_df = mysumstats.get_top(
                **top_variants_kwargs
            )
            if top_df is not None:
                top_df.to_csv(f"{args.out_prefix}_top_variants.tsv", sep="\t", index=False)
                print(f"Extracted {len(top_df)} top variants to {args.out_prefix}_top_variants.tsv")
            else:
                print("No top variants identified.", file=sys.stderr)
                Path(f"{args.out_prefix}_top_variants.tsv").touch()
        except Exception as e:
            print(f"Error getting top variants: {e}", file=sys.stderr)
            sys.exit(1)

    # Generate Manhattan plot
    if args.manhattan:
        print("Generating Manhattan plot.")
        try:
            manhattan_kwargs = json.load(open(args.manhattan_kwargs_json))
            manhattan_kwargs["build"] = args.build
            manhattan_kwargs["anno_gtf_path"] = args.gtf
            manhattan_kwargs["save"] = f"{args.out_prefix}_manhattan.png"
            mysumstats.plot_mqq(
                **manhattan_kwargs
            )
            print(f"Generated Manhattan plot at {args.out_prefix}_manhattan.png")
        except Exception as e:
            print(f"Error generating Manhattan plot: {e}", file=sys.stderr)
            sys.exit(1)

    # Generate QQ plot
    if args.qq:
        print("Generating QQ plot.")
        try:
            qq_kwargs = json.load(open(args.qq_kwargs_json))
            qq_kwargs["build"] = args.build
            qq_kwargs["save"] = f"{args.out_prefix}_qq.png"
            mysumstats.plot_mqq(
                **qq_kwargs
            )
            print(f"Generated QQ plot at {args.out_prefix}_qq.png")
        except Exception as e:
            print(f"Error generating QQ plot: {e}", file=sys.stderr)
            sys.exit(1)
    
    # Generate Brisbane plot
    if args.brisbane:
        print("Generating Brisbane plot.")
        try:
            brisbane_kwargs = json.load(open(args.brisbane_kwargs_json))
            brisbane_kwargs["build"] = args.build
            brisbane_kwargs["anno_gtf_path"] = args.gtf
            brisbane_kwargs["save"] = f"{args.out_prefix}_brisbane.png"
            mysumstats.plot_mqq(
                **brisbane_kwargs
            )
            print(f"Generated Brisbane plot at {args.out_prefix}_brisbane.png")
        except Exception as e:
            print(f"Error generating Brisbane plot: {e}", file=sys.stderr)
            sys.exit(1)
    
    # Generate regional association plots for lead variants
    if args.regional:
        print("Generating regional association plots for lead variants.")
        try:
            if lead_df is not None and not lead_df.empty:
                for i, row in lead_df.iterrows():
                    regional_plots_kwargs = json.load(open(args.regional_kwargs_json))
                    regional_plots_kwargs["build"] = args.build
                    regional_plots_kwargs["region"] = [row["CHR"], row["POS"] - 500000, row["POS"] + 500000]
                    regional_plots_kwargs["region_ref"] = row["rsID"]
                    regional_plots_kwargs["vcf_path"] = args.pop_ref_vcf
                    regional_plots_kwargs["gtf_path"] = args.gtf
                    regional_plots_kwargs["save"] = f"{args.out_prefix}_region_{i}.png"
                    mysumstats.plot_mqq(
                        **regional_plots_kwargs
                    )
                    print(f"Generated regional plot for lead variant {i} at {args.out_prefix}_region_{i}.png")
        except Exception as e:
            print(f"Error generating regional plots: {e}", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    main()
