"""Build the plot-ready cache (analysis/cache/) from raw Pathways results and REMIND runs.

Run from analysis/ on a machine that holds the raw data (e.g. the cluster).
The cache for each version is written to cache/<version>/.

    python build_cache.py --version v11 --output-root /path/to/output --remind-folder /path/to/remind_runs/custom_v11
    python build_cache.py --version v10 --output-folder output       # flat folder without version subfolders
    python build_cache.py --version v11 --only overview_main metals  # rebuild selected datasets
"""
import argparse
import glob
import hashlib
import os
import shutil
import socket
import subprocess
import sys
from datetime import datetime

import pandas as pd
import yaml

sys.path.append("./helpers")
from data_processing import (  # noqa: E402
    generate_variable_mapping_from_list,
    get_plotting_data,
    harmonize_errordata,
)
from cache import CACHE_ROOT, config_dir, read_manifest, version_dir, save_dataset, save_frame, write_manifest  # noqa: E402

SETTINGS = {
    "use_adapted_pm": True,
    "use_adapted_cc": True,
    "expected_no_of_result_files": 54,
}
# main scenarios plus the low/high adoption variants of the intervention scenario (from v11 on)
OVERVIEW_LABELS = ["NPi", "1.5deg_base", "1.5deg_intervs", "1.5deg_intervs-low", "1.5deg_intervs-high"]
REMIND_YEARS = [2005, 2010, 2015, 2020, 2025, 2030, 2035, 2040, 2045, 2050,
                2055, 2060, 2070, 2080, 2090, 2100]
REMIND_SUFFIX = "_w_redistribution.mif"
# configuration files stored with each cache version (glob patterns, relative to --config-dir)
CONFIG_SNAPSHOT = ["pathways_variable_list.yml", "selected_methods.yml",
                   "deterministic_categories.yml", "premise_config*.csv"]


def snapshot_configs(src_dir, version, cache_root):
    """Copy the configuration files into cache/<version>/config/; return {file: sha256}."""
    dest = config_dir(version, cache_root)
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    hashes = {}
    for pattern in CONFIG_SNAPSHOT:
        matches = sorted(glob.glob(os.path.join(src_dir, pattern)))
        if not matches:
            print(f"WARNING: no configuration file {pattern} in {src_dir}.")
        for fp in matches:
            shutil.copy2(fp, dest)
            with open(fp, "rb") as f:
                hashes[os.path.basename(fp)] = hashlib.sha256(f.read()).hexdigest()
    return hashes


def load_variable_mapping(config_folder="config"):
    with open(os.path.join(config_folder, "pathways_variable_list.yml"), "r") as varfile:
        all_variables = yaml.safe_load(varfile)
    return generate_variable_mapping_from_list(all_variables, biomass_allocation=True)


def processing_settings(expected_files=None):
    """Keyword arguments for get_plotting_data taken from SETTINGS."""
    return {
        "use_adapted_pm": SETTINGS["use_adapted_pm"],
        "use_adapted_cc": SETTINGS["use_adapted_cc"],
        "expected_no_of_result_files": expected_files or SETTINGS["expected_no_of_result_files"],
    }


def pathways_data(output_folder, mapping, scens, resultsfolder, **kwargs):
    return get_plotting_data(output_folder, scens, mapping, resultsfolder=resultsfolder,
                             return_folders=True, **processing_settings(), **kwargs)


def build_overview(output_folder, mapping, resultsfolder, mc_resultsfolder, datacols, mc_datacols):
    data, folders = pathways_data(output_folder, mapping, OVERVIEW_LABELS, resultsfolder,
                                  datacols=datacols)
    errdata, mc_folders = pathways_data(output_folder, mapping, OVERVIEW_LABELS, mc_resultsfolder,
                                        datacols=mc_datacols)
    # MC results are harmonized to the deterministic totals, so both must exist for a label
    common = [lbl for lbl in data if lbl in errdata]
    for lbl in sorted(set(data) ^ set(errdata)):
        print(f"WARNING: {lbl} has only {'deterministic' if lbl in data else 'MC'} results "
              f"({resultsfolder}/{mc_resultsfolder}); not included in the MC dataset.")
    harmonized = harmonize_errordata({lbl: data[lbl] for lbl in common},
                                     {lbl: errdata[lbl] for lbl in common}) if common else {}
    mc_folders = {lbl: f for lbl, f in mc_folders.items() if lbl in common}
    return (data, folders), (harmonized, mc_folders)


REGIONAL_COLS = ["location", "region", "impact_category", "year"]
N_REMIND_REGIONS = 12  # results_region holds one file per chunk and REMIND region


def build_regional(output_folder, mapping, expected_files):
    """Regionalized results of the overview scenarios (results_region), with ecoinvent
    locations mapped to REMIND regions ('IAM location'); 'region' is the demand region.

    Returns ((data, folders), location_mapping). Needs premise for the location mapping.
    """
    data, folders = get_plotting_data(
        output_folder, OVERVIEW_LABELS, mapping, resultsfolder="region", datacols=REGIONAL_COLS,
        return_folders=True, aggregate_per_file=True, **processing_settings(expected_files))
    if not data:
        return ({}, folders), None
    try:
        from premise.geomap import Geomap
    except ImportError:
        print("WARNING: premise is not installed; the regional dataset needs it to map "
              "ecoinvent locations to REMIND regions.")
        return ({}, folders), None

    geo = Geomap("remind")
    locations = sorted(set().union(*(df["location"].unique() for df in data.values())))
    loc_map = pd.DataFrame({"location": locations,
                            "IAM location": [geo.ecoinvent_to_iam_location(loc) for loc in locations]})
    loc2iam = loc_map.set_index("location")["IAM location"].to_dict()
    regional = {}
    for lbl, df in data.items():
        df = df.assign(**{"IAM location": df["location"].map(loc2iam)})
        regional[lbl] = df.groupby(["IAM location", "region", "impact_category", "year"])["value"].sum().reset_index()
    return (regional, folders), loc_map


def build_remind_world(remind_folder, suffix=REMIND_SUFFIX):
    dflist, files = [], []
    for fp in sorted(os.listdir(remind_folder)):
        if fp.endswith(suffix):
            df = pd.read_csv(os.path.join(remind_folder, fp), sep=";")
            df = df[df["Region"] == "World"]
            cols = ["Scenario", "Variable"] + [str(y) for y in REMIND_YEARS]
            df = df[cols].set_index(["Scenario", "Variable"]).melt(
                ignore_index=False, var_name="Year", value_name="Value").reset_index()
            df["Year"] = df["Year"].astype(int)
            dflist.append(df)
            files.append(os.path.join(remind_folder, fp))
    if not dflist:
        raise FileNotFoundError(f"No *{suffix} files in {remind_folder}.")
    return pd.concat(dflist, ignore_index=True), files


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return None


def main():
    datasets = ["overview_main", "overview_MC", "interventions_2050", "metals", "metals_MC", "regional",
                "remind_world"]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", nargs="+", choices=datasets, default=datasets,
                        help="Datasets to (re)build. Default: all.")
    parser.add_argument("--version", required=True, help="Version name, e.g. v11. Cache goes to <cache-root>/<version>.")
    parser.add_argument("--output-root", default="output",
                        help="Folder containing one subfolder of Pathways results per version. Default: output.")
    parser.add_argument("--output-folder", default=None,
                        help="Folder with Pathways results; overrides <output-root>/<version>.")
    parser.add_argument("--remind-folder", default="../data/remind_runs", help="Folder with REMIND .mif files.")
    parser.add_argument("--remind-suffix", default=REMIND_SUFFIX,
                        help=f"File-name ending of the REMIND files to read. Default: {REMIND_SUFFIX} "
                             "(v11 runs used _w_redistribution.mif).")
    parser.add_argument("--cache-root", default=CACHE_ROOT, help=f"Cache root folder. Default: {CACHE_ROOT}.")
    parser.add_argument("--config-dir", default="config",
                        help="Folder with the configuration files used for this version "
                             "(variable list, methods, premise config). Default: config.")
    parser.add_argument("--expected-files", type=int, default=SETTINGS["expected_no_of_result_files"],
                        help="Number of result files per complete results_* folder (version-dependent, "
                             f"e.g. 53 for v10, 54 for v11). Default: {SETTINGS['expected_no_of_result_files']}.")
    parser.add_argument("--expected-region-files", type=int, default=None,
                        help="Number of files per complete results_region folder. "
                             f"Default: {N_REMIND_REGIONS} x --expected-files (e.g. 648 for v11).")
    args = parser.parse_args()
    SETTINGS["expected_no_of_result_files"] = args.expected_files
    SETTINGS["expected_no_of_region_files"] = args.expected_region_files or N_REMIND_REGIONS * args.expected_files

    version, cache_root = args.version, args.cache_root
    output_folder = args.output_folder or os.path.join(args.output_root, version)
    if not os.path.isdir(output_folder):
        raise FileNotFoundError(f"Pathways results folder {output_folder} not found.")
    print(f"Building cache version {version} from {output_folder}")

    selected = set(args.only)
    mapping = load_variable_mapping(args.config_dir)
    config_hashes = snapshot_configs(args.config_dir, version, cache_root)
    sources = {}
    missing = []
    missing_labels = {}

    def store(name, data, folders, requested=None):
        if requested is not None:
            absent = [lbl for lbl in requested if lbl not in data]
            if absent:
                missing_labels[name] = absent
                print(f"WARNING: dataset {name} lacks labels {absent}.")
        if not data:
            # remove a stale file from an earlier build, so that notebooks fail clearly
            stale = os.path.join(version_dir(version, cache_root), f"{name}.parquet")
            if os.path.exists(stale):
                os.remove(stale)
            missing.append(name)
            print(f"WARNING: no complete results for dataset {name}; not cached.")
            return
        save_dataset(name, data, version, cache_root)
        sources[name] = folders
        print(f"Saved {name}: labels {list(data.keys())}")

    if selected & {"overview_main", "overview_MC"}:
        (main, f_main), (mc, f_mc) = build_overview(
            output_folder, mapping, "main", "MC",
            datacols=["sector", "act_category", "year", "impact_category"],
            mc_datacols=["year", "impact_category", "sample index"])
        store("overview_main", main, f_main, OVERVIEW_LABELS)
        store("overview_MC", mc, f_mc, OVERVIEW_LABELS)

    if selected & {"metals", "metals_MC"}:
        (met, f_met), (met_mc, f_met_mc) = build_overview(
            output_folder, mapping, "metals", "metalsMC",
            datacols=["sector", "impact_category", "year"],
            mc_datacols=["sample index", "impact_category", "year"])
        store("metals", met, f_met, OVERVIEW_LABELS)
        store("metals_MC", met_mc, f_met_mc, OVERVIEW_LABELS)

    if "regional" in selected:
        (reg, f_reg), loc_map = build_regional(output_folder, mapping, SETTINGS["expected_no_of_region_files"])
        store("regional", reg, f_reg, OVERVIEW_LABELS)
        if loc_map is not None:
            save_frame("regional_location_mapping", loc_map, version, cache_root)

    if "interventions_2050" in selected:
        data, folders = pathways_data(
            output_folder, mapping, "all", "main",
            include_level_in_label=False,
            replace_in_label={"SSP2-PkBudg750-": ""},
            datacols=["act_category", "year", "impact_category"],
            select_cols={"year": 2050})
        store("interventions_2050", data, folders)

    if "remind_world" in selected:
        df, files = build_remind_world(args.remind_folder, args.remind_suffix)
        save_frame("remind_world", df, version, cache_root)
        sources["remind_world"] = files
        print(f"Saved remind_world: scenarios {list(df['Scenario'].unique())}")

    manifest = read_manifest(version, cache_root)
    manifest.update({
        "updated": datetime.now().isoformat(timespec="seconds"),
        "host": socket.gethostname(),
        "git_commit": git_commit(),
        "version": version,
        "output_folder": os.path.abspath(output_folder),
        "remind_folder": os.path.abspath(args.remind_folder) if "remind_world" in selected
                         else manifest.get("remind_folder"),
        "remind_suffix": args.remind_suffix if "remind_world" in selected else manifest.get("remind_suffix"),
        "settings": SETTINGS,
        "config_dir": os.path.abspath(args.config_dir),
        "config_files": config_hashes,
    })
    manifest.setdefault("datasets", {})
    for name, src in sources.items():
        manifest["datasets"][name] = {"built": datetime.now().isoformat(timespec="seconds"), "sources": src,
                                      "missing_labels": missing_labels.get(name, [])}
    for name in missing:
        manifest["datasets"][name] = {"built": None, "missing": True}
    write_manifest(manifest, version, cache_root)
    print(f"Cache written to {os.path.abspath(version_dir(version, cache_root))}")
    if missing:
        print(f"WARNING: datasets not cached (no complete results): {missing}")


if __name__ == "__main__":
    main()
