#!/usr/bin/env python3
"""
GWASLab scatter CLI Wrapper

Scatter plot comparing two columns from sumstats using gl.scatter().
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
load_sumstats_dataframe = _COMMON_MODULE.load_sumstats_dataframe


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scatter plot comparing two summary statistics columns using GWASLab.",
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
        "--x",
        required=True,
        type=str,
        help="Column name for x-axis."
    )
    parser.add_argument(
        "--y",
        required=True,
        type=str,
        help="Column name for y-axis."
    )
    parser.add_argument(
        "--out",
        required=True,
        type=str,
        help="Output image file path (e.g. out.png, out.pdf)."
    )

    # Options
    parser.add_argument(
        "--sep",
        type=str,
        default="\t",
        help="Field delimiter if flat file."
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
    except Exception as error:
        if args.sumstats_file_fmt == "pickle":
            raise
        print(
            f"Could not load as GWASLab Sumstats; reading as a table instead: {error}",
            file=sys.stderr
        )
        mysumstats = load_sumstats_dataframe(args, sep=args.sep)

    kwargs = {
        "df": mysumstats,
        "x": args.x,
        "y": args.y,
        "save": args.out
    }

    if args.title:
        kwargs["title"] = args.title
    if args.fig_kwargs_json:
        kwargs["fig_kwargs"] = json.loads(args.fig_kwargs_json)

    try:
        gl.scatter(**kwargs)
        print(f"Successfully generated scatter plot: {args.out}")
    except Exception as e:
        print(f"Error generating scatter plot: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
