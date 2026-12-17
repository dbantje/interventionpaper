# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

Research code for the paper "Targeted interventions can ensure environmental co-benefits from energy decarbonization". REMIND scenarios are converted to prospective LCA databases with Premise; scenario-wide impacts are then computed with Pathways. There is no package, test suite, or linter. The project consists of a pipeline of scripts plus plotting scripts (`analysis/plot.py`, `analysis/plots/`).

The raw data are produced on the cluster by a pipeline that is **not** managed by git. Steps 00–02 in this repository are a condensed version of that pipeline. In practice, this repository is used mainly to process raw results into a cache and to plot them.

## Working rules

- **No git operations** (add, commit, branch, push, tags, PRs). The user does all git work.
- Never delete or overwrite raw data (`analysis/output/`, `data/remind_runs/`, cluster folders). Rename them only temporarily for tests, and restore them afterwards.

## Environment

- Python 3.11 (`conda create --name ENV python=3.11.10 pip`, then `pip install -r requirements.txt`).
- `premise` and `pathways` are installed from **forks** (`dbantje/premise@interventionpaper_v10`, `dbantje/pathways@interventionpaper`), pinned to branches, not commits. Features used here (e.g. `intervention_scenarios`, `shares_adjustments`, `gains_masks`, `classification_system="interventionpaper"`, `deterministic_categories`) exist only in these forks. Upstream documentation may not match.
- Steps 00–02 require an ecoinvent 3.10.1 license (cutoff). Brightway project name: `scenarioLCA_3.10.1`.
- On the local Windows machine, `python` is not on PATH in Git Bash. For the cache and plotting steps, use `~/.conda/envs/mainenv/python.exe`. This environment has pandas, pyarrow, seaborn, yaml and PIL, but not premise or pathways.

## Pipeline

All scripts in `analysis/` use paths relative to `analysis/` (`config/`, `output/`, `cache/`, `../data/`). **Run them with `analysis/` as the working directory.** `fetch_data.py` is the exception: run it from the repository root.

| Step | Command | Role |
|---|---|---|
| Data | `python fetch_data.py --source cluster\|zenodo [--version V] [--raw]` (repo root) | Without `--raw`: copies the cache to `analysis/cache/<version>/`. Cluster: via scp from `remote_cache` in git-ignored `analysis/config/cluster.yml` (template `cluster.example.yml`); without `--version`, all versions. Zenodo: cache DOI (`CACHE_ZENODO_DOI`) not yet set. With `--raw` (Zenodo only): REMIND `.mif` files to `data/remind_runs/`, Pathways results to `analysis/output/` |
| 00 | `python 00_setup_ecoinvent.py` | Imports ecoinvent into Brightway (credentials hard-coded as placeholders) |
| 01 | `python 01_run_premise_from_config.py [--config ...] [--group G ...] [--years 2025,2050] [--clear_inventory_cache]` | One Premise `PathwaysDataPackage` per row of `config/premise_config.csv` (all rows, or only the rows of the given `group`s) → `output/<title>_<timestamp>/pathways_datapackage.zip`. Not tested locally (premise not installed) |
| 02 | `python 02_prepare_and_run_pathways.py` | Four passes of `helpers/generate_pathways_config.py` + `helpers/02_run_pathways_from_config.py`: main methods, metals, MC, metals MC (suffixes `main`, `metals`, `MC`, `metalsMC`) |
| Cache | `python build_cache.py --version V [--output-root R \| --output-folder F] [--remind-folder M] [--remind-suffix S] [--config-dir C] [--expected-files N] [--expected-region-files N] [--only DATASET ...] [--cache-root CR]` | Reduces raw results to plot-ready parquet files in `cache/<version>/` via `get_plotting_data` / `harmonize_errordata`. Takes about 1 min and produces about 7 MB for v10 (raw data: about 800 MB) |
| 03 | `python plot.py --version V [V ...] [--group main\|ed\|si \| --only FIGURE ...] [--stats] [--show] [--list]` | Figures. Read **only** the cache, never the raw data. One module per figure in `plots/` (see below). Figures saved as `figures/<name>_<version>.png` (PDF on request via `formats` of `save_figure`; all versions in one folder) |

To reproduce figures only, fetch the cache and run step 03. Skip steps 00–02.

## Cache (`analysis/helpers/cache.py`, `analysis/build_cache.py`)

- One cache per data version: `cache/<version>/` contains
  - `<dataset>.parquet`
  - `manifest.json`: version, host, build commit, settings, raw-data/REMIND/config paths, source folder per dataset, SHA-256 of config files, missing datasets
  - `config/`: snapshot of the configuration files (`CONFIG_SNAPSHOT`: variable list, methods, deterministic categories, `premise_config*.csv`) taken from `--config-dir`
- Datasets:
  - `overview_main`, `overview_MC`, `metals`, `metals_MC` (`OVERVIEW_LABELS`: `NPi`, `1.5deg_base`, `1.5deg_intervs`, `1.5deg_intervs-low`, `1.5deg_intervs-high`; MC data already harmonized). Labels without complete results are skipped and listed under `missing_labels` in the manifest; MC datasets only contain labels that have both deterministic and MC results, and pass `validate_mc` (identical impact categories in deterministic and MC results, all harmonized values finite); failing labels are listed under `invalid_labels` in the manifest
  - `regional` (used by `SI_regional_*`): regionalized results (`results_region`, one file per chunk and REMIND region) of the `OVERVIEW_LABELS` scenarios, columns `IAM location` (ecoinvent location of the impact, mapped to a REMIND region or `World` with `premise.geomap.Geomap("remind")`; for climate change and ozone depletion always `World`, `GLOBAL_IMPACT_PATTERNS`), `region` (demand region), `impact_category`, `part`, `year`, `value`. `part` is `positive`/`negative` for climate change and `total` otherwise: `split_climate_change` (passed as `file_transform` to `get_plotting_data`/`prepare_dataframe`) takes the sign per variable, demand region, impact category and year, after summing over locations and before summing over variables. Regional datasets built before this change have no `part` column; the regional figures then ask for a rebuild. Built with `aggregate_per_file=True` (each of the 648 files is aggregated directly after reading, to limit memory). **Needs premise in the build environment**; without premise, the dataset is skipped with a warning. Expected files: `--expected-region-files`, default 12 × `--expected-files`. The location mapping is stored as frame `regional_location_mapping`. Derived from `dev/test_geomapping.ipynb`
  - `interventions_2050` (all scenarios including the low/high variants, 2050 only; `plots/common.py: interventions` selects the scenarios of the waterfall sequences)
  - `remind_world` (REMIND files ending in `--remind-suffix`, default `_w_redistribution.mif` (v11); v10 needs `_feedstock.mif`; World region)
- API:
  - `load_dataset(name, version)` returns the same `{label: DataFrame}` dict as `get_plotting_data`, so the downstream functions in `data_processing.py` work on either.
  - `load_frame` returns plain DataFrames.
  - `load_config(name, version)` reads the config snapshot; `load_premise_config(version)` and `remind_scenarios(titles, version)` read the premise config snapshot. Figure code takes configuration from the snapshot, **not** from `config/`.
  - `save_figure(fig, name, version)`.
  - Plot-style files (`PE_plotstyles.csv`) belong to the plotting code and stay in `config/`.
- Scenario check (`check_scenarios` in `build_cache.py`): the scenario folders are compared with the titles in the single `premise_config*.csv` of `--config-dir`. Configured scenarios without folder and folders without config entry are reported and recorded in the manifest (`scenario_check`); the configured scenarios are also the expected labels of `interventions_2050` (`missing_labels`). Warnings only. With the current (v11) `config/premise_config.csv`, a v10 build reports the 74 low/high variants as missing, which is expected.
- Datasets without complete results are skipped with a warning, and stale files of that dataset are removed. Figures that need such a dataset then fail with an error that lists the available versions and the fetch/build command.
- New data needed by a figure: add the dataset to `build_cache.py`, then load it in `plots/common.py` (or in the figure module). Processing settings live in `SETTINGS` in `build_cache.py` (`use_adapted_pm/cc`; `expected_no_of_result_files`, overridden by `--expected-files`).

## Figures (`analysis/plot.py`, `analysis/plots/`)

- `plots/__init__.py`: `GROUPS` (`main`: `main_fig*`, `ed`: `ED_*`, `si`: `SI_*`) and `FIGURES`. Module name = figure file name.
- Each figure module defines `make(version) -> (fig, tables)`; `tables` is a dict of DataFrames/Series with the numbers quoted in the manuscript (`main_fig1_stemplot`, `main_fig2_endpoint_overview`, `SI_remind_final_energy`, `SI_remind_biomass`), printed and saved to `figures/stats/` with `--stats`. Modules run alone with `python -m plots.<name> --version V`.
- `plots/common.py`: path setup for `helpers/`, constants (`BASEYEAR`, `SCEN_YEAR`, `TICKLABELS`, `MAIN_RUNS`, waterfall sequences), cached loaders per version (`overview`, `metals`, `interventions`, `remind`, `pe_data`; they return deep copies, so figures cannot change each other's data), shared figure code (`waterfall_figure`, `stacked_area_figure`), and `units(...)`, which updates `ENDPOINT2UNIT`/`MIDPOINT2UNIT` of `plotting_functions` only temporarily. The figures therefore do not depend on the order in which they run.
- `plot.py` uses the Agg backend (unless `--show`), closes each figure, continues after a failing figure and returns exit code 1 at the end.
- Uptake variants (`*_uptake`): NZ and NZ-SCI with low/central/high uptake (`1.5deg_intervs-low/-high`; `UPTAKE_SCEN_YEAR`, `uptake_style` in `plots/common.py`). `SI_endpoint_overview_uptake` uses the layout of main figure 2 (`endpoint_overview_figure`), `SI_midpoints_human_health_uptake` / `SI_midpoints_ecosystem_quality_uptake` that of the ED midpoint figures (`midpoints_figure`). They need v11 or later; for v10 they fail with a clear error, so `plot.py --version v10` reports them (and the two regional figures) as failed.
- Regional figures (`SI_regional_human_health`, `SI_regional_ecosystem_quality`; `regional`, `regional_figure` in `plots/common.py`, derived from `dev/test_geomapping.ipynb`): midpoints of one endpoint by demand region (left) and impacted location (right; REMIND region or `World`), relative to the 2025 total of each midpoint. Climate change appears as two rows (positive and negative emissions), both relative to the 2025 positive emissions, because negative emissions are close to zero in 2025. Need the `regional` dataset (v11 on).
- Panel letters: `label_axes` (`plotting_functions`) places them in axes fractions, so in short panels they collide with neighbouring tick labels. `label_panels` (`plots/common.py`) places them at a fixed offset in points above the top-left corner; all figures with panel letters use `label_panels`. `midpoints_figure` (ED midpoint figures and their uptake variants) additionally wraps and aligns the left y-labels (`fig.align_ylabels`) and uses `hspace=0.35`; `regional_figure` uses `tight_layout(h_pad=2.5)`.
- Reversed variants (`main_fig2_endpoint_overview_reversed`, `main_fig3_waterfall_interventions_reversed`, group `main`): ecosystem quality before human health. `endpoint_overview_figure` and `waterfall_figure` take `endpoints` (default `ENDPOINT_ORDER` in `plots/common.py`); in figure 2 the detail midpoints on the right follow the endpoint order (`DETAIL_MIDPOINTS`).
- `SI_midpoint_endpoint_mapping`: schematic without data; midpoints (boxes, `midpoint2hex`) linked to endpoints (`endpoint_colors`). Links are derived from the impact categories of `overview_main`.
  `SI_midpoint_endpoint_mapping_faded`: the same schematic with climate change and energy resources faded out (`mapping_figure(version, faded=...)`, `FADE_ALPHA`).
  `SI_midpoint_endpoint_mapping_faded_lt`: as `_faded`, with the boxes of human toxicity, ionising radiation, ecotoxicity and eutrophication (`SPLIT_LT`; long-term shares 61–95 % in 2050, CP) split into short-term (left, `ST_FRACTION`) and long-term parts (lightened, hatch `..` as in main figure 2; `split_lt=...`).
  `SI_midpoint_endpoint_mapping_faded_lt_split`: as `_faded_lt`, with human health and ecosystem quality each split into a short-term box (all midpoints link to it) above a long-term box (hatched; only the `split_lt` midpoints link to it); `split_endpoints=...`.
  All mapping variants are sized for a 16:9 slide: they fill the height between slide title and footer (saved 6.15 × 5.8 in, 1844 × 1740 px at 300 dpi; aspect ratio of the original layout). `FIGSIZE = (5.95, 5.6)` plus 0.1 in padding per side from `bbox_inches="tight"`; fonts in `FONT`, `LINEWIDTH` (`SI_midpoint_endpoint_mapping.py`).
- New figure: add a module with `make(version)` and its name to `GROUPS`.

## Scenario folders and labels (`helpers/data_processing.py`)

- Folder names follow `<scenario>_<YYYYMMDD>_<HHMMSS>` (`split_scenario_folder`). Each folder contains `results_<suffix>/` with parquet chunk files (`.gzip`).
- From v11 on, every scenario with an intervention has adoption variants `<scenario>-low` and `<scenario>-high`. They are cached exactly like their parent scenarios.
- `build_lbl2fp` matches the main scenarios by exact name (`MAIN_SCENARIO_LABELS`); their variants get `<main label>-low/-high` (`main_scenario_label`, e.g. `1.5deg_intervs-low`). Other labels: `"<intervention> - <level>"` (`central` if there is no level suffix), or the scenario name without `SSP2-PkBudg750-` when `include_level=False`.
- Several folders for one label are resolved by `find_result_folder`, which takes the newest folder (by timestamp) whose `results_<suffix>` passes `check_result_files`: only files named `results_chunk<i>_<group>`, chunk indices `0..k-1` in every group with the same `k` (one group per REMIND region in `results_region`), and the expected total number of files. Group (region) names themselves are not validated. The local `output/` contains incomplete 20260530 duplicates of the three main scenarios, so the 20260529 folders are used.

## Versioning

- Data versions (`v10`, `v11`, ...) are defined by the cluster pipeline. In this repository they appear only as cache/figure versions and `--version` of `plot.py`. Git tags here are for code releases (Zenodo) only, not for data versions.
- `v10`: local `analysis/output/` (flat, no version subfolder; corresponds to Zenodo raw data), 53 result files per folder. Build with `python build_cache.py --version v10 --output-folder output --expected-files 53 --remind-suffix _feedstock.mif` (the defaults are set for v11).
- `v11`: cluster, scenario folders including `-low`/`-high` variants, 54 result files per folder, additional `results_region`. Complete `results_region` (648 files = 54 chunks × 12 regions) for all five main runs (as of 2026-12-03); MC of `all-interventions-low` is now complete as well. The premise runs used REMIND `*_w_redistribution.mif` (`--remind-suffix _w_redistribution.mif`), and the intervention scenarios use other REMIND scenarios than v10 (e.g. `lowbio110EJ-1stgenlim0p6EJ`). The REMIND figures take these names from the config snapshot (`remind_scenarios(MAIN_RUNS, version)` in `helpers/cache.py`, called in `plots/common.py: remind`, based on the `filepath` column).
- The v11 cache rebuilt on 2026-12-03 (16:13) has valid `metals`/`metals_MC` (20 RELICS metal categories); all 15 figures are produced. It was built with commit 60dbee3, so its manifest has no `scenario_check`/`invalid_labels` yet (the cluster clone does not have the later uncommitted changes).
- Fork states of Premise/Pathways and descriptions of the changes per data version are not recorded in this repository.

## Cluster

- `ssh hpc` (alias). Working directory `/p/projects/ariadne/scenarioLCA/` (not a git repository): raw data `output/<version>/`, REMIND `remind_runs/custom_<version>/`, configs `config/`. Login prints module-load error messages; filter them out. Use `ssh -o BatchMode=yes`. Access may fail without VPN.
- Inspect the cluster with read-only commands only. `build_cache.py` is run by the user in a separate clone of this repository on the cluster:
  ```
  python build_cache.py --version v11 --output-root /p/projects/ariadne/scenarioLCA/output \
      --remind-folder /p/projects/ariadne/scenarioLCA/remind_runs/custom_v11 \
      --remind-suffix _w_redistribution.mif \
      --config-dir <config folder used for v11> --expected-files 54
  ```
  As a Slurm job: `mkdir -p logs; sbatch submit_build_cache.sh <same arguments>` in `analysis/` (account `remind-r`, qos `short`, conda env `scenarioLCA`, logs in `analysis/logs/`, git-ignored).
  `remote_cache` in `cluster.yml` must point to `<clone>/analysis/cache` (still a placeholder).

## Testing changes

There are no tests. Check changes as follows:
1. Rebuild the cache into a temporary root (`--cache-root _tmpcache`) and compare it with `cache/v10` (`pd.testing.assert_frame_equal`, including label order).
2. Figures: copy the current `figures/*.png` to a temporary reference folder, rename `analysis/output` and `data/remind_runs` temporarily, run `python plot.py --version v10 v11 --stats`, restore the folders, and compare each PNG with its reference pixel by pixel (PIL + numpy; the refactoring from notebooks to scripts gave identical pixels). `cache/v11` is available locally once fetched.

## Key configuration (`analysis/config/`)

- `premise_config.csv` (`;`-separated, `#` comments): one scenario per row; column `group` (`main`, `broad`, `single`, `recyclingExtra`, `fwExtra`, `bwExtra`) can be used to select rows with `--group`. Intervention levels `low/central/high`. `interventions` and `shares_adjustments` use the syntax `name:scen,name:scen` or `all:scen`. Valid intervention names are listed in `ALL_INTERVENTIONS` in `01_run_premise_from_config.py`. Share groups and scenarios (`frozen/low/central/high/intervention`) come from `adjusted_secondary_shares.csv`.
- `pathways_config_generated.csv` is **generated** by `helpers/generate_pathways_config.py`, which scans every `output/*` folder containing `pathways_datapackage.zip`. Do not edit it by hand.
- `selected_methods.yml` contains the LCIA method lists (`main_methods`, `metal_methods`). `pathways_variable_list.yml` lists the REMIND variables. `deterministic_categories.yml` assigns methods to the activity categories run without uncertainty in MC mode.
- These files change between data versions. The version-specific copy is the snapshot in `cache/<version>/config/`.

## Destructive behaviour

`helpers/02_run_pathways_from_config.py` performs the following deletions:
- wipes the existing `results_<suffix>/` folder next to each datapackage,
- clears the Pathways cache directory,
- **deletes the datapackage** (`rmtree(p.data.base_path)`) after each run.

Regenerating datapackages with step 01 is slow. Keep copies before rerunning step 02.

`data/remind_runs/`, `analysis/output/`, `analysis/cache/`, `analysis/figures/`, `analysis/config/cluster.yml`, `analysis/export/`, `analysis/pathways_temp/` and `CLAUDE.md` itself are git-ignored.
