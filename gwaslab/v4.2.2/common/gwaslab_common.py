import json
from pathlib import Path

import gwaslab as gl
import pandas as pd


def _load_sumstats_metadata(args):
    if not getattr(args, "sumstats_metadata_json", None):
        raise ValueError("--sumstats_metadata_json is required for table input")
    with open(args.sumstats_metadata_json, encoding="utf-8") as metadata_file:
        sumstats_metadata = json.load(metadata_file)
    if not isinstance(sumstats_metadata, dict):
        raise ValueError("Sumstats metadata JSON must contain a JSON object")
    return sumstats_metadata


def load_sumstats(args):
    if args.sumstats_file_fmt == "pickle":
        sumstats = gl.load_pickle(args.sumstats_file)
        if sumstats is None:
            raise FileNotFoundError(f"Sumstats pickle not found: {args.sumstats_file}")
        if not isinstance(sumstats, gl.Sumstats):
            raise TypeError("Sumstats pickle must contain a GWASLab Sumstats object")
        return sumstats
    if args.sumstats_file_fmt != "table":
        raise ValueError(f"Unsupported sumstats format: {args.sumstats_file_fmt}")
    sumstats_metadata = _load_sumstats_metadata(args)
    kwreadargs = sumstats_metadata.pop("kwreadargs", {})
    if not isinstance(kwreadargs, dict):
        raise ValueError("'kwreadargs' in Sumstats metadata JSON must be a JSON object")
    if getattr(args, "out_all_cols", False):
        if sumstats_metadata.get("tab_fmt") not in ["csv", "tsv"]:
            raise ValueError("Unsupported tabular format in sumstats metadata")
        sep = "," if sumstats_metadata.get("tab_fmt") == "csv" else "\t"
        sumstats_df = pd.read_csv(args.sumstats_file, sep=sep, dtype=str)
        return gl.Sumstats(sumstats_df, **sumstats_metadata)
    else:
        sumstats_metadata["sumstats"] = args.sumstats_file
        return gl.Sumstats(**sumstats_metadata, **kwreadargs)


def load_sumstats_dataframe(args, sep="\t"):
    if args.sumstats_file_fmt == "pickle":
        return load_sumstats(args).data
    if args.sumstats_file_fmt != "table":
        raise ValueError(f"Unsupported sumstats format: {args.sumstats_file_fmt}")
    sumstats_metadata = _load_sumstats_metadata(args)
    sumstats_path = args.sumstats_file

    readargs = sumstats_metadata.get("readargs", {})
    kwreadargs = sumstats_metadata.get("kwreadargs", {})
    if readargs is None:
        readargs = {}
    if kwreadargs is None:
        kwreadargs = {}
    if not isinstance(readargs, dict) or not isinstance(kwreadargs, dict):
        raise ValueError("'readargs' and 'kwreadargs' must be JSON objects")
    duplicate_keys = readargs.keys() & kwreadargs.keys()
    if duplicate_keys:
        duplicates = ", ".join(sorted(duplicate_keys))
        raise ValueError(f"Sumstats metadata repeats reader options: {duplicates}")

    read_kwargs = {**readargs, **kwreadargs}
    read_kwargs.setdefault("sep", sep)
    return pd.read_csv(sumstats_path, **read_kwargs)


def match_sumstats_metadata(sumstats_files, formats, metadata_paths):
    if len(sumstats_files) != len(formats):
        raise ValueError("Provide one --sumstats_file_fmt for each --sumstats_file")
    metadata_paths = metadata_paths or []
    if len(metadata_paths) != formats.count("table"):
        raise ValueError("Provide one --sumstats_metadata_json for each table input")
    metadata_iter = iter(metadata_paths)
    return [next(metadata_iter) if fmt == "table" else None for fmt in formats]


def save_sumstats(mysumstats, out_prefix, out_fmt="gwaslab", gzip=True, out_cols=[], filter_no_rsid=False, formatbook_path="/data/inputs/formatbook.json"):
    Path(out_prefix).parent.mkdir(parents=True, exist_ok=True)
    # Filter out rows without rsID if requested
    if filter_no_rsid:
        mysumstats.data = mysumstats.data[mysumstats.data["rsID"].notna()]
    # Determine the final set of output columns based on user-specified columns and available data
    final_out_cols = []
    extra_cols = []
    if out_cols is not None and isinstance(out_cols, list) and len(out_cols)> 0:
        with open(formatbook_path, "r") as f:
            formatbook = json.load(f)
        for col in out_cols:
            if col in mysumstats.data.columns:
                final_out_cols.append(col)
        mysumstats.data = mysumstats.data[final_out_cols]
        # Get a list of requested output columns that are not in the formatbook
        if len(final_out_cols) > 0:
            if out_fmt in formatbook and 'format_dict' in formatbook[out_fmt]:
                extra_cols = [col for col in out_cols if col not in formatbook[out_fmt].get('format_dict', {}).keys()]
    # Save the sumstats in the requested format, including any extra columns not defined in the formatbook
    if out_fmt == "pickle":
        mysumstats.to_pickle(f'{out_prefix}.pkl')
    elif out_fmt == "gsf":
        mysumstats.to_gsf(f'{out_prefix}.gsf')
    else:
        mysumstats.to_format(out_prefix, fmt=out_fmt, gzip=gzip, cols=extra_cols)
