# Research code for "Targeted interventions can ensure environmental co-benefits from energy decarbonization"

## Overview

This repository contains research software for the article **"Targeted interventions can ensure environmental co-benefits from energy decarbonization"**.

It uses scenarios from the [REMIND model](https://github.com/remindmodel/remind) to generate prospective LCA databases, and assesses scenario-wide environmental impacts with [Pathways](https://github.com/polca/pathways).



## How to use

### System requirements

This software can be run on a standard computer with Python (version 3.11) installed. It has been tested both on a Windows 10 and a Linux-based Cluster environment.

### Ecoinvent data license

To be able to run the full analysis including prospective LCA (generation of databases  with [Premise](https://github.com/polca/premise) and macro-scale assessment using Pathways), an ecoinvent license valid for version 3.10.1 is needed. Licenses can be purchased at https://ecoinvent.org/licenses/.

### Installing software dependencies

To install the necessary Python dependencies, set up a software environment e.g. with conda

```
conda create --name ENVNAME python=3.11.10 pip
```

activate it using

```
conda activate ENVNAME
```

and install the dependencies

```
pip install -r requirements.txt
```

### Obtaining data

The figures are produced from a small, plot-ready cache, which is derived from the raw REMIND scenario files and Pathways outputs. There is one cache per data version in `analysis/cache/<version>/` (e.g. `v10`, `v11`). The plotting script selects the version with `--version`. The cache can be obtained in one of the following ways (run from the repository root):

- from a cluster on which the cache was built (connection settings in `analysis/config/cluster.yml`, template: `analysis/config/cluster.example.yml`):
  ```
  python fetch_data.py --source cluster --version v11
  ```
  Without `--version`, all cached versions are copied.
- from Zenodo (available once the record containing the cache is published):
  ```
  python fetch_data.py --source zenodo
  ```

The raw REMIND scenario files and Pathways outputs (https://doi.org/10.5281/zenodo.20458541) can be downloaded with

```
python fetch_data.py --source zenodo --raw
```

### Building the cache

With raw data available (downloaded or regenerated, see below), build the cache from within the `analysis` folder:

```
cd analysis
python build_cache.py --version v11 --output-root /path/to/output --remind-folder /path/to/remind_runs/custom_v11 --expected-files 54
```

The Pathways results are read from `<output-root>/<version>`. A folder without version subfolders can be given directly with `--output-folder`; e.g. for the data downloaded from Zenodo (version `v10`):

```
python build_cache.py --version v10 --output-folder output --expected-files 53 --remind-suffix _feedstock.mif
```

From `v11` on, each scenario with an intervention has low and high adoption variants (`<scenario>-low`, `<scenario>-high`), which are cached like their parent scenarios (e.g. labels `1.5deg_intervs-low`, `1.5deg_intervs-high`). For `v11`, the REMIND input files end in `_w_redistribution.mif` (`--remind-suffix _w_redistribution.mif`). Regionalized results (`results_region`, available from `v11` on for the main scenarios) are cached as dataset `regional`, with the ecoinvent locations of the impacts mapped to REMIND regions. This mapping requires premise in the environment used to build the cache. A results folder counts as complete only if it contains exactly the chunk files `0..N-1` (for each region in `results_region`). The scenario folders are also compared with the scenarios in `premise_config*.csv` of `--config-dir`; missing scenarios are listed in the manifest (`scenario_check`). `--expected-files` is the number of result files in a complete `results_*` folder (53 for `v10`, 54 for `v11`). Datasets without complete results are skipped with a warning. MC results are cached only if they have the same impact categories as the deterministic results and give finite values after scaling to the deterministic totals; otherwise they are listed as invalid in the manifest. Single datasets can be rebuilt with `--only`, e.g. `python build_cache.py --version v11 --only metals metals_MC`. If several result folders exist for one scenario, the newest folder with a complete set of result files is used; `analysis/cache/<version>/manifest.json` records the version, the settings and the folders used. The configuration files used for a version (variable list, LCIA methods, premise config) are copied to `analysis/cache/<version>/config/` (select their source folder with `--config-dir`); the figure code reads the configuration from there, so that each cache version is self-contained.

### Generating LCA output

(If you just want to replicate figures, obtain the cache and skip this step.)

All analysis scripts use paths relative to the `analysis` folder, so run the following commands from within it:

```
cd analysis
```

First set up a Brightway project (fill in your ecoinvent credentials)

```
python 00_setup_ecoinvent.py
```

Then, generate datapackages for Pathways with Premise:

```
python 01_run_premise_from_config.py
```

The scenarios are defined in `config/premise_config.csv`. Use `--group` to run only some groups of scenarios (column `group`), e.g. `python 01_run_premise_from_config.py --group main`.

Lastly, run the scenario-wide assessment with Pathways:

```
python 02_prepare_and_run_pathways.py
```


### Replicating figures

With the cache in `analysis/cache/<version>/`, the figures of the main text, the extended data section and the SI are produced with `plot.py` (run in `analysis/`):
```
python plot.py --version v11                    # all figures
python plot.py --version v11 --group main       # groups: main, ed (extended data), si
python plot.py --version v11 --only main_fig1_stemplot
python plot.py --version v10 v11 --stats        # several versions; also the numbers quoted in the text
python plot.py --list                           # figure names and groups
```
Each figure has its own script in `analysis/plots/` (named like the figure file), which can also be run alone, e.g. `python -m plots.main_fig1_stemplot --version v11`. The SI figures `SI_endpoint_overview_uptake`, `SI_midpoints_human_health_uptake` and `SI_midpoints_ecosystem_quality_uptake` (NZ-SCI with low, central and high uptake) and the regional figures `SI_regional_human_health` and `SI_regional_ecosystem_quality` require the adoption variants and therefore data version `v11` or later. With `--stats`, the numbers quoted in the manuscript (e.g. midpoint shares, reductions) are printed and saved as `analysis/figures/stats/<figure>_<table>_<version>.csv`.

The figures are saved as `analysis/figures/<name>_<version>.png` (other formats via the `formats` argument of `save_figure`). All versions share one folder, so the same figure of different versions appears side by side.


## How to cite this work

David Bantje, Sperring, E., Hahn Menacho, A. J., Sacchi, R., Dürrwächter, J., Rodrigues, R., Müßel, J., Hasse, R., Bauer, C.& Luderer, G. (2026). Research code for "Targeted interventions can ensure environmental co-benefits from energy decarbonization" (Version v1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.20492395

## License

The code contained in this repository is available for use under an [MIT License](https://opensource.org/license/mit).
