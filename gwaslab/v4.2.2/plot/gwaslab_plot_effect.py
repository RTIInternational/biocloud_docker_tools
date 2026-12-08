#!/usr/bin/env python3
"""
GWASLab plot_effect CLI Wrapper

Plot effect sizes with optional EAF and SNP r^2 side panels using gl.plot_effect().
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
        description="Plot effect sizes with optional EAF and SNPR2 panels using GWASLab.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    # Required inputs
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
        help="Output image file path (e.g. out.png, out.pdf)."
    )
    parser.add_argument(
        "--x",
        required=True,
        type=str,
        help="Column name for effect size (e.g. BETA, OR)."
    )
    parser.add_argument(
        "--y",
        required=True,
        type=str,
        help="Column name for variants or labels."
    )

    # Options
    parser.add_argument(
        "--se",
        type=str,
        default="SE",
        help="Standard error column name."
    )
    parser.add_argument(
        "--eaf",
        type=str,
        default="EAF",
        help="Effect allele frequency column."
    )
    parser.add_argument(
        "--eaf_panel",
        action="store_true",
        default=False,
        help="Include EAF side panel."
    )
    parser.add_argument(
        "--snpvar_panel",
        action="store_true",
        default=False,
        help="Include SNP variance panel."
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Figure title."
    )
    parser.add_argument(
        "--fig_kwargs_json",
        type=str,
        default=None,
        help="JSON string for fig_kwargs."
    )

    return parser.parse_args()


def main():
    args = parse_args()

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)

    try:
        mysumstats = load_sumstats(args)
    except Exception as e:
        print(f"Error loading summary statistics: {e}", file=sys.stderr)
        sys.exit(1)

    kwargs = {
        "x": args.x,
        "y": args.y,
        "se": args.se,
        "eaf": args.eaf,
        "save": args.out
    }

    if args.eaf_panel:
        kwargs["eaf_panel"] = args.eaf_panel
    if args.snpvar_panel:
        kwargs["snpvar_panel"] = args.snpvar_panel
    if args.title:
        kwargs["title"] = args.title
    if args.fig_kwargs_json:
        kwargs["fig_kwargs"] = json.loads(args.fig_kwargs_json)

    try:
        mysumstats.plot_effect(**kwargs)
        print(f"Successfully generated effect plot: {args.out}")
    except Exception as e:
        print(f"Error generating plot_effect: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
