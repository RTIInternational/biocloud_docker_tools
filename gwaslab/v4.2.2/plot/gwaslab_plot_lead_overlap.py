#!/usr/bin/env python3
"""
GWASLab plot_lead_overlap CLI Wrapper

Venn or UpSet plot of lead variant / loci overlap across studies using gl.plot_lead_overlap().
"""

import argparse
import importlib.util
import json
import sys
from pathlib import Path
import gwaslab as gl

_SCRIPT_DIR = Path(__file__).resolve().parent
_COMMON_DIR = _SCRIPT_DIR.parent / "common"
if not (_COMMON_DIR / "gwaslab_common.py").is_file():
    _COMMON_DIR = _SCRIPT_DIR / "common"
sys.path.insert(0, str(_COMMON_DIR))
_COMMON_SPEC = importlib.util.spec_from_file_location(
    "gwaslab_common", _COMMON_DIR / "gwaslab_common.py"
)
if _COMMON_SPEC is None or _COMMON_SPEC.loader is None:
    raise ImportError(f"Cannot load gwaslab_common from {_COMMON_DIR}")
_COMMON_MODULE = importlib.util.module_from_spec(_COMMON_SPEC)
_COMMON_SPEC.loader.exec_module(_COMMON_MODULE)
load_sumstats = _COMMON_MODULE.load_sumstats


def parse_args():
    parser = argparse.ArgumentParser(
        description="Venn/UpSet diagram of lead variant overlap across studies using GWASLab.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    # Required inputs
    parser.add_argument(
        "--sumstats_file",
        required=True,
        nargs="+",
        type=str,
        help="Paths to summary statistics files, one per input."
    )
    parser.add_argument(
        "--sumstats_file_fmt",
        required=True,
        nargs="+",
        choices=["pickle", "table"],
        type=str,
        help="Input formats, one per summary statistics file."
    )
    parser.add_argument(
        "--sumstats_metadata_json",
        nargs="+",
        type=str,
        help="Metadata JSON files for table inputs, in table order."
    )
    parser.add_argument(
        "--out",
        required=True,
        type=str,
        help="Output image file path (e.g. out.png, out.pdf)."
    )

    # Options
    parser.add_argument(
        "--titles",
        nargs="+",
        default=None,
        help="Labels/titles for each study."
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="auto",
        choices=["auto", "venn", "upset"],
        help="Plot mode ('venn', 'upset', or 'auto')."
    )
    parser.add_argument(
        "--build",
        type=str,
        default="19",
        help="Genome build ('19' or '38')."
    )
    parser.add_argument(
        "--sig_level",
        type=float,
        default=5e-8,
        help="Significance threshold for lead variants."
    )
    parser.add_argument(
        "--windowsizekb",
        type=int,
        default=500,
        help="Window size (kb) for lead variant extraction."
    )
    parser.add_argument(
        "--windowsizekb_for_overlap",
        type=int,
        default=1000,
        help="Window size (kb) for locus overlap determination."
    )
    parser.add_argument(
        "--show_genes",
        action="store_true",
        default=True,
        help="Show annotated gene names."
    )
    parser.add_argument(
        "--show_counts",
        action="store_true",
        default=True,
        help="Show counts in overlap regions."
    )
    parser.add_argument(
        "--sort_by",
        type=str,
        default="count",
        choices=["count", "degree"],
        help="Sorting mode for UpSet plot."
    )
    parser.add_argument(
        "--fig_kwargs_json",
        type=str,
        default=None,
        help="JSON string for fig_kwargs."
    )

    args = parser.parse_args()
    try:
        args.metadata_paths = _COMMON_MODULE.match_sumstats_metadata(
            args.sumstats_file, args.sumstats_file_fmt, args.sumstats_metadata_json
        )
    except ValueError as error:
        parser.error(str(error))
    return args


def main():
    args = parse_args()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    objects = [
        load_sumstats(argparse.Namespace(
            sumstats_file=sumstats_path, sumstats_file_fmt=fmt, sumstats_metadata_json=metadata_path
        ))
        for sumstats_path, fmt, metadata_path in zip(args.sumstats_file, args.sumstats_file_fmt, args.metadata_paths)
    ]

    kwargs = {
        "objects": objects,
        "mode": args.mode,
        "build": args.build,
        "sig_level": args.sig_level,
        "windowsizekb": args.windowsizekb,
        "windowsizekb_for_overlap": args.windowsizekb_for_overlap,
        "show_genes": args.show_genes,
        "show_counts": args.show_counts,
        "sort_by": args.sort_by,
        "save": args.out
    }

    if args.titles:
        kwargs["titles"] = args.titles
    if args.fig_kwargs_json:
        kwargs["fig_kwargs"] = json.loads(args.fig_kwargs_json)

    try:
        gl.plot_lead_overlap(**kwargs)
        print(f"Successfully generated lead overlap plot: {args.out}")
    except Exception as e:
        print(f"Error generating plot_lead_overlap: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
