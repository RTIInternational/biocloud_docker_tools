# GWASLab Docker Tool (v4.2.2)

## Description

This Docker image provides [GWASLab](https://cloufield.github.io/gwaslab/) (v4.2.2), a comprehensive Python toolkit for processing, standardizing, quality control, harmonizing, and visualizing GWAS summary statistics.

- **Documentation**: [https://cloufield.github.io/gwaslab/](https://cloufield.github.io/gwaslab/)
- **Repository**: [https://github.com/Cloufield/gwaslab](https://github.com/Cloufield/gwaslab)

---

## Features

- **Loading and Formatting**: Auto-detects headers or converts between common GWAS formats (PLINK, REGENIE, SAIGE, METAL, LDSC, MAGMA, GWAS-SSF, VCF, etc.).
- **Standardization & Normalization**: Standardizes variant IDs, chromosome/position notations, alleles, and genome builds (including liftover).
- **Quality Control**: Checks statistics sanity, removes extreme values, converts between equivalent statistics (BETA/SE, OR, P, Z, CHISQ, MLOG10P), and filters on MAF/INFO.
- **Harmonization**: Assigns rsIDs, aligns reference alleles using FASTA/VCF reference files, and infers strand for ambiguous/palindromic variants.
- **Visualization**: Manhattan plots, QQ plots, MQQ plots, Miami plots, Brisbane plots, Regional association plots, and genetic correlation heatmaps.

---

## Build Instructions

```bash
docker build -t rtibiocloud/gwaslab:v4.2.2 biocloud_docker_tools/gwaslab/v4.2.2/
```

---

## Usage

### Sumstats CLI Scripts

Sumstats wrappers generally load the file supplied with `--sumstats_file`. Specify `--sumstats_file_fmt table` for a table or `--sumstats_file_fmt pickle` for a GWASLab Sumstats pickle. Run any wrapper with `--help` for its specific arguments.

Shared `Sumstats` loading and formatted output helpers live in `common/gwaslab_common.py`. The Docker image copies this module to `/opt/common/` alongside the wrappers.

Table inputs require `--sumstats_metadata_json` with a JSON object of `Sumstats()` constructor parameters; use `templates/sumstats_metadata_template.json` as a starting point. `--sumstats_file` overrides any `sumstats` value in the metadata. Put additional reader keyword arguments in its `kwreadargs` object. Pickle inputs do not require metadata and must contain a GWASLab `Sumstats` object; only load trusted pickle files.

For wrappers using `--out_fmts`, `gsf` writes `<out_prefix>.gsf` using GWASLab's default Parquet compression.
For multi-input plotters, supply one format per file and one metadata JSON per table, in table order. For `gwaslab_plot_ld_block.py`, the file and format are optional together; table input also requires metadata.

#### Core (`sumstats/core/`)

| Script | GWASLab Method | Description |
| --- | --- | --- |
| `gwaslab_sumstats_basic_check.py` | `mysumstats.basic_check()` | All-in-one QC pipeline |
| `gwaslab_sumstats_harmonize.py` | `mysumstats.harmonize()` | Reference-based harmonization pipeline |
| `gwaslab_sumstats_liftover.py` | `mysumstats.liftover()` | UCSC chain-based genome build liftover |
| `gwaslab_sumstats_summary.py` | `mysumstats.summary()` | Generate structured QC summary report |
| `gwaslab_sumstats_lookup_status.py` | `mysumstats.lookup_status()` | Decode and summarize 7-digit STATUS codes |
| `gwaslab_sumstats_infer_build.py` | `mysumstats.infer_build()` | Infer genome build using HapMap3 SNPs |
| `gwaslab_sumstats_set_build.py` | `mysumstats.set_build()` | Set genome build in status and metadata |
| `gwaslab_sumstats_sort_coordinate.py` | `mysumstats.sort_coordinate()` | Sort variants by chromosome and position |
| `gwaslab_sumstats_sort_column.py` | `mysumstats.sort_column()` | Sort columns into standard GWAS order |
| `gwaslab_sumstats_fill_data.py` | `mysumstats.fill_data()` | Derive missing statistics (Z, P, MLOG10P, etc.) |
| `gwaslab_sumstats_check_ref.py` | `mysumstats.check_ref()` | Check NEA alignment with reference FASTA |
| `gwaslab_sumstats_infer_strand.py` | `mysumstats.infer_strand()` | Infer strand for palindromic SNPs/indels using VCF |
| `gwaslab_sumstats_flip_allele_stats.py` | `mysumstats.flip_allele_stats()` | Adjust statistics after strand/allele flipping |
| `gwaslab_sumstats_assign_rsid.py` | `mysumstats.assign_rsid()` | Assign rsIDs from reference VCF/TSV |
| `gwaslab_sumstats_assign_rsid2.py` | `mysumstats.assign_rsid2()` | Assign rsIDs from reference VCF/BCF or lookup TSV |
| `gwaslab_sumstats_rsid_to_chrpos.py` | `mysumstats.rsid_to_chrpos()` | Assign coordinates from rsIDs via HDF5/VCF |
| `gwaslab_sumstats_rsid_to_chrpos2.py` | `mysumstats.rsid_to_chrpos2()` | Assign coordinates from rsIDs via HDF5 lookups |
| `gwaslab_sumstats_check_af.py` | `mysumstats.check_af()` | Check DAF difference vs reference VCF |
| `gwaslab_sumstats_infer_af.py` | `mysumstats.infer_af()` | Infer EAF from reference VCF |
| `gwaslab_sumstats_to_format.py` | `mysumstats.to_format()` | Export to LDSC, PLINK, METAL, SSF, etc. |
| `gwaslab_sumstats_report.py` | `mysumstats.report()` | Generate complete HTML QC report |

GWASLab 4.2.2 can raise an `UnboundLocalError` when `assign_rsid2()` uses a TSV without a VCF/BCF and variants need assignment. Use a VCF/BCF reference with `--ref_rsid_vcf`; `--ref_rsid_tsv` can also be supplied as a reusable lookup.

For `rsid_to_chrpos2()`, provide a directory of pre-generated chromosome HDF5 lookup files with `--ref_hdf5` or use `--ref_vcf` to select the directory containing them. The VCF is not converted automatically. Keep only one reference set in the directory. A single HDF5 file may be supplied, but GWASLab does not infer CHR from it. Set `--build` to the reference build (for example `19` or `38`); it defaults to `99` (unknown).

#### Fix (`sumstats/fix/`)

| Script | GWASLab Method | Description |
| --- | --- | --- |
| `gwaslab_sumstats_fix_id.py` | `mysumstats.fix_id()` | Standardize SNPID and rsID formatting |
| `gwaslab_sumstats_fix_chr.py` | `mysumstats.fix_chr()` | Standardize chromosome notations |
| `gwaslab_sumstats_fix_pos.py` | `mysumstats.fix_pos()` | Validate genomic base-pair positions |
| `gwaslab_sumstats_fix_allele.py` | `mysumstats.fix_allele()` | Validate and uppercase allele strings |
| `gwaslab_sumstats_remove_dup.py` | `mysumstats.remove_dup()` | Deduplicate variants and multi-allelic sites |
| `gwaslab_sumstats_check_sanity.py` | `mysumstats.check_sanity()` | Check statistics against reasonable ranges |
| `gwaslab_sumstats_check_data_consistency.py` | `mysumstats.check_data_consistency()` | Check consistency among related statistics |
| `gwaslab_sumstats_normalize_allele.py` | `mysumstats.normalize_allele()` | Normalize indel representations |
| `gwaslab_sumstats_flip_snpid.py` | `mysumstats.flip_snpid()` / `strip_snpid()` | Flip or strip SNPID strings |

#### Filter (`sumstats/filter/`)

| Script | GWASLab Method | Description |
| --- | --- | --- |
| `gwaslab_sumstats_filter_value.py` | `mysumstats.filter_value()` | Filter variants using query expressions |
| `gwaslab_sumstats_filter_in_out.py` | `mysumstats.filter_in()` / `filter_out()` | Filter in/out by column thresholds |
| `gwaslab_sumstats_filter_region.py` | `mysumstats.filter_region()` / `exclude_hla()` | Region, BED, and HLA filtering |
| `gwaslab_sumstats_filter_variant_types.py` | `mysumstats.filter_snp()` / `filter_indel()` / `filter_palindromic()` / `filter_hapmap3()` | Filter by variant type (SNP, indel, palindromic, HM3) |
| `gwaslab_sumstats_search.py` | `mysumstats.search()` / `filter_flanking()` / `random_variants()` / `get_proxy()` | Search variants, extract flanking windows, or find LD proxies |

#### Downstream (`sumstats/downstream/`)

| Script | GWASLab Method | Description |
| --- | --- | --- |
| `gwaslab_sumstats_get_lead.py` | `mysumstats.get_lead()` | Extract lead variants with sliding window |
| `gwaslab_sumstats_get_top.py` | `mysumstats.get_top()` / `get_density()` | Extract top variants, calculating density when needed |
| `gwaslab_sumstats_get_novel.py` | `mysumstats.get_novel()` | Identify novel associations |
| `gwaslab_sumstats_anno_gene.py` | `mysumstats.anno_gene()` | Annotate nearest gene names |
| `gwaslab_sumstats_get_per_snp_r2.py` | `mysumstats.get_per_snp_r2()` / `get_ess()` | Calculate per-SNP R2, F-stats, and effective N |
| `gwaslab_sumstats_get_gc.py` | `mysumstats.get_gc()` | Calculate Genomic Inflation Factor (Lambda GC) |
| `gwaslab_sumstats_infer_ancestry.py` | `mysumstats.infer_ancestry()` | Infer ancestry using Fst comparisons |
| `gwaslab_sumstats_abf_finemapping.py` | `mysumstats.abf_finemapping()` | Approximate Bayes Factor fine-mapping |
| `gwaslab_sumstats_clump.py` | `mysumstats.clump()` | PLINK2-based LD clumping |
| `gwaslab_sumstats_ldsc.py` | `mysumstats.estimate_h2_by_ldsc()` / `estimate_rg_by_ldsc()` | Heritability (h2) and genetic correlation (rg) via LDSC |

### Plotting CLI Scripts

This Docker image includes dedicated command-line plotting wrappers located in `/opt/plot/` (and on `PATH`):

| Script | GWASLab function | Description |
| --- | --- | --- |
| `gwaslab_plot_mqq.py` | `mysumstats.plot_mqq()` | Manhattan, QQ, Manhattan-QQ, regional, and Brisbane density plots |
| `gwaslab_plot_compare_effect.py` | `gl.compare_effect()` | Compare effect sizes between two GWAS datasets |
| `gwaslab_plot_miami2.py` | `gl.plot_miami2()` | Mirrored Manhattan (Miami) plot comparing two traits |
| `gwaslab_plot_forest.py` | `gl.plot_forest()` | Forest plot for meta-analysis study effects |
| `gwaslab_plot_ld_block.py` | `gl.plot_ld_block()` | Inverted triangular LD matrix plot |
| `gwaslab_plot_lead_overlap.py` | `gl.plot_lead_overlap()` | Venn / UpSet diagram of lead variant overlap across studies |
| `gwaslab_plot_power.py` | `gl.plot_power()` / `gl.plot_power_x()` | Theoretical GWAS power curves (quantitative or binary) |
| `gwaslab_plot_rg.py` | `gl.plot_rg()` | Genetic correlation heatmap from LDSC results |
| `gwaslab_plot_sankey.py` | `gl.plot_sankey()` | Sankey / alluvial diagram across categorical columns |
| `gwaslab_plot_scatter.py` | `gl.scatter()` | Scatter plot comparing two sumstats columns |
| `gwaslab_plot_stacked_mqq.py` | `gl.plot_stacked_mqq()` | Multi-study stacked Manhattan / QQ / regional panels |
| `gwaslab_plot_trumpet.py` | `mysumstats.plot_trumpet()` | Trumpet plot (MAF vs effect size with power curves) |
| `gwaslab_plot_phenogram.py` | `mysumstats.plot_phenogram()` | Karyotype-style phenogram plot with cytobands |
| `gwaslab_plot_daf.py` | `mysumstats.plot_daf()` | Allele frequency comparison (DAF/EAF vs RAF) |
| `gwaslab_plot_gwheatmap.py` | `mysumstats.plot_gwheatmap()` | Genome-wide association heatmap |
| `gwaslab_plot_effect.py` | `mysumstats.plot_effect()` | Effect sizes with optional EAF/SNPR2 side panels |
| `gwaslab_plot_pipcs.py` | `mysumstats.plot_pipcs()` | Fine-mapping credible sets and PIP regional plot |
| `gwaslab_plot_associations.py` | `mysumstats.plot_associations()` | Trait association heatmap |

### Reference Data CLI Scripts (`reference/`)

| Script | GWASLab Function | Description |
| --- | --- | --- |
| `gwaslab_download_ref.py` | `gl.download_ref()` | Download reference files (HapMap3, 1000G, FASTA, chain, etc.) |
| `gwaslab_check_format.py` | `gl.check_format()` | Inspect predefined header mappings for GWAS format presets |
| `gwaslab_download_sumstats.py` | `gl.download_sumstats()` | Download GWAS Catalog summary statistics by GCST accession |
| `gwaslab_get_power.py` | `gl.get_power()` | Calculate statistical power for association studies |
| `gwaslab_process_vcf_to_hfd5.py` | `gl.process_vcf_to_hfd5()` | Convert an indexed VCF to chromosome-specific HDF5 rsID lookup files |

For `gwaslab_process_vcf_to_hfd5.py`, the VCF must have a matching `.tbi` or `.csi` index alongside it. GWASLab 4.2.2 can misidentify hg38 RefSeq contigs as hg19 because the two builds share the mitochondrial accession. For hg38, supply `--chr_dict_json` with a JSON object mapping VCF contig names to chromosome numbers, for example `{"NC_000001.11": 1, "NC_012920.1": 25}`. Include all chromosomes to be processed. Check the logged chromosome list, row counts, and errors before using the output; per-chromosome errors can be logged without failing the overall conversion.

### Workflow CLI Scripts (`workflows/`)

| Script | Description |
| --- | --- |
| `gwaslab_workflows_basic_qc_and_id_update.py` | Run basic QC and update variant IDs using optional reference data |
| `gwaslab_workflows_downstream_analysis_and_plots.py` | Extract lead or top variants and generate association plots |

The downstream workflow requires GTF, population reference VCF, and dbSNP VCF inputs. Each enabled analysis or plot requires its corresponding kwargs JSON file; `--regional` also requires `--lead_variants`. Example kwargs files are available in `templates/`.

#### CLI Example

```bash
docker run --rm -v /path/to/data:/data rtibiocloud/gwaslab:v4.2.2 \
    gwaslab_plot_mqq.py \
        --sumstats_file /data/sumstats.tsv \
        --sumstats_file_fmt table \
        --sumstats_metadata_json /data/sumstats_metadata.json \
        --mode mqq \
        --sig_level 5e-8 \
        --anno \
        --out /data/manhattan_qq.png
```

### Interactive Python / Script Execution

Run a Python script using GWASLab in a container:

```bash
docker run --rm -v /path/to/data:/data rtibiocloud/gwaslab:v4.2.2 \
    python3 /data/run_gwaslab.py
```

### Python Example

```python
import gwaslab as gl

# Load GWAS summary statistics (auto-detects format)
mysumstats = gl.Sumstats("/data/raw_sumstats.tsv.gz", fmt="auto")

# Perform basic QC and standardization
mysumstats.basic_check()

# Standardize variant IDs and normalize alleles
mysumstats.fix_id()

# Generate Manhattan and QQ plots
mysumstats.plot_mqq(save="/data/mqq_plot.png")

# Export to standard format
mysumstats.to_format("/data/standardized_sumstats.tsv.gz", fmt="gwaslab")
```

---

## Contact

For questions or inquiries about this Docker image, please contact Nathan Gaddis at <ngaddis@rti.org>.
