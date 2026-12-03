"""Storage of plot-ready datasets in analysis/cache/<version>/.

Datasets are dicts {label: DataFrame} (as returned by get_plotting_data) or
plain DataFrames. Each is stored as one parquet file; a manifest.json per
version records how the cache was built.
"""
import json
import os

import pandas as pd

CACHE_ROOT = "cache"
MANIFEST = "manifest.json"
LABEL_COL = "label"

FETCH_HINT = (
    "Fetch it from the repository root with "
    "'python fetch_data.py --source cluster --version {version}' (or '--source zenodo'), "
    "or build it with 'python build_cache.py --version {version}' in analysis/."
)


def version_dir(version, cache_root=CACHE_ROOT):
    return os.path.join(cache_root, version)


def available_versions(cache_root=CACHE_ROOT):
    if not os.path.isdir(cache_root):
        return []
    return sorted(d for d in os.listdir(cache_root)
                  if os.path.isfile(os.path.join(cache_root, d, MANIFEST)))


def _path(name, version, cache_root=CACHE_ROOT):
    return os.path.join(version_dir(version, cache_root), f"{name}.parquet")


def _check_exists(fp, version, cache_root):
    if not os.path.exists(fp):
        raise FileNotFoundError(
            f"Cache file {fp} not found. Available versions: {available_versions(cache_root) or 'none'}. "
            + FETCH_HINT.format(version=version))


def save_dataset(name, ddict, version, cache_root=CACHE_ROOT):
    """Save a {label: DataFrame} dict as one parquet file with a label column."""
    if not ddict:
        raise ValueError(f"Dataset {name} is empty; no complete result folders were found.")
    os.makedirs(version_dir(version, cache_root), exist_ok=True)
    frames = []
    for lbl, df in ddict.items():
        if LABEL_COL in df.columns:
            raise ValueError(f"Column '{LABEL_COL}' is reserved (dataset {name}, label {lbl}).")
        frames.append(df.assign(**{LABEL_COL: lbl}))
    pd.concat(frames, ignore_index=True).to_parquet(_path(name, version, cache_root), index=False)


def load_dataset(name, version, cache_root=CACHE_ROOT):
    """Load a dataset saved with save_dataset as {label: DataFrame}, preserving label order."""
    fp = _path(name, version, cache_root)
    _check_exists(fp, version, cache_root)
    df = pd.read_parquet(fp)
    return {
        lbl: df[df[LABEL_COL] == lbl].drop(columns=LABEL_COL).reset_index(drop=True)
        for lbl in df[LABEL_COL].unique()
    }


def save_frame(name, df, version, cache_root=CACHE_ROOT):
    os.makedirs(version_dir(version, cache_root), exist_ok=True)
    df.to_parquet(_path(name, version, cache_root), index=False)


def load_frame(name, version, cache_root=CACHE_ROOT):
    fp = _path(name, version, cache_root)
    _check_exists(fp, version, cache_root)
    return pd.read_parquet(fp)


def read_manifest(version, cache_root=CACHE_ROOT):
    fp = os.path.join(version_dir(version, cache_root), MANIFEST)
    if not os.path.exists(fp):
        return {}
    with open(fp, "r", encoding="utf-8") as f:
        return json.load(f)


def write_manifest(manifest, version, cache_root=CACHE_ROOT):
    os.makedirs(version_dir(version, cache_root), exist_ok=True)
    with open(os.path.join(version_dir(version, cache_root), MANIFEST), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, default=str)


# --- configuration snapshots and figures -------------------------------------

CONFIG_SUBDIR = "config"
FIGURE_ROOT = "figures"


def config_dir(version, cache_root=CACHE_ROOT):
    return os.path.join(version_dir(version, cache_root), CONFIG_SUBDIR)


def load_config(name, version, cache_root=CACHE_ROOT):
    """Load a configuration snapshot stored with the cache version (YAML or ;-separated CSV)."""
    import yaml

    fp = os.path.join(config_dir(version, cache_root), name)
    _check_exists(fp, version, cache_root)
    if name.endswith((".yml", ".yaml")):
        with open(fp, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    if name.endswith(".csv"):
        return pd.read_csv(fp, sep=";", keep_default_na=False, comment="#")
    with open(fp, "r", encoding="utf-8") as f:
        return f.read()


def save_figure(fig, name, version, figure_root=FIGURE_ROOT, formats=("png",), dpi=300):
    """Save a figure as <figure_root>/<name>_<version>.<format>; all versions share one folder,
    so the same figure of two versions sorts next to each other."""
    os.makedirs(figure_root, exist_ok=True)
    for fmt in formats:
        fig.savefig(os.path.join(figure_root, f"{name}_{version}.{fmt}"), dpi=dpi, bbox_inches="tight")


def load_premise_config(version, cache_root=CACHE_ROOT):
    """Load the premise config snapshot (premise_config*.csv) of a cache version."""
    import glob

    matches = sorted(glob.glob(os.path.join(config_dir(version, cache_root), "premise_config*.csv")))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one premise_config*.csv in {config_dir(version, cache_root)}, "
                                f"found {len(matches)}. Rebuild the cache with build_cache.py.")
    return pd.read_csv(matches[0], sep=";", keep_default_na=False, comment="#")


def remind_scenarios(titles, version, cache_root=CACHE_ROOT):
    """REMIND scenario names (e.g. 'SSP2-PkBudg750-lowbio110EJ-1stgenlim0p6EJ') of premise runs,
    taken from the REMIND file names ('remind_<scenario>_<suffix>.mif') in the premise config snapshot."""
    config = load_premise_config(version, cache_root).set_index("title")
    missing = [t for t in titles if t not in config.index]
    if missing:
        raise KeyError(f"Scenarios {missing} not in the premise config of version {version}.")
    names = []
    for t in titles:
        fname = os.path.basename(config.loc[t, "filepath"])
        if not fname.startswith("remind_"):
            raise ValueError(f"Unexpected REMIND file name for {t}: {fname}")
        names.append(fname[len("remind_"):].split("_")[0])
    return names
