"""Fetch data for the analysis. Run from the repository root.

    python fetch_data.py --source cluster --version v11   # cache of one version from the cluster (scp)
    python fetch_data.py --source cluster                 # all cached versions from the cluster
    python fetch_data.py --source zenodo                  # cache from Zenodo
    python fetch_data.py --source zenodo --raw            # raw REMIND runs and Pathways results from Zenodo

The cluster connection is configured in analysis/config/cluster.yml
(template: analysis/config/cluster.example.yml).
"""
import argparse
import os
import shutil
import subprocess
from zipfile import ZipFile

import yaml

CACHE_ROOT = os.path.join("analysis", "cache")
CLUSTER_CONFIG = os.path.join("analysis", "config", "cluster.yml")

RAW_ZENODO_DOI = "https://doi.org/10.5281/zenodo.20458541"
CACHE_ZENODO_DOI = None  # set once the Zenodo record containing the cache is published
DOWNLOAD_FOLDER = "zenodo_download"


def get_zipfile_from_folder(dirpath):
    for filename in os.listdir(dirpath):
        if filename.endswith(".zip"):
            return os.path.join(dirpath, filename)
    raise FileNotFoundError("No zip file found in the directory.")


def copy_contents(src, dest):
    os.makedirs(dest, exist_ok=True)
    for item in os.listdir(src):
        s = os.path.join(src, item)
        d = os.path.join(dest, item)
        if os.path.isdir(s):
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)


def download_zenodo(doi, targets):
    """Download and extract a Zenodo record; copy extracted folders {src: dest}."""
    from zenodo_get import download

    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
    try:
        print(f"Downloading {doi} ...")
        download(doi, output_dir=DOWNLOAD_FOLDER)
        print("Extracting downloaded data...")
        with ZipFile(get_zipfile_from_folder(DOWNLOAD_FOLDER), "r") as zip_ref:
            zip_ref.extractall(DOWNLOAD_FOLDER)
        for src, dest in targets.items():
            print(f"Copying {src} to {dest} ...")
            copy_contents(os.path.join(DOWNLOAD_FOLDER, src), dest)
    finally:
        shutil.rmtree(DOWNLOAD_FOLDER, ignore_errors=True)


def fetch_cluster(version=None):
    if not os.path.exists(CLUSTER_CONFIG):
        raise FileNotFoundError(
            f"{CLUSTER_CONFIG} not found. Copy analysis/config/cluster.example.yml and fill it in.")
    with open(CLUSTER_CONFIG, "r") as f:
        cfg = yaml.safe_load(f)

    remote_cache = cfg["remote_cache"].rstrip("/")
    cmd = ["scp", "-r"] + list(cfg.get("scp_options") or [])
    if version is None:
        # copies <remote_cache> into analysis/, i.e. all versions into analysis/cache/
        if os.path.basename(remote_cache) != "cache":
            raise ValueError("Without --version, remote_cache must end in a folder named 'cache'.")
        cmd += [f"{cfg['host']}:{remote_cache}", os.path.dirname(CACHE_ROOT)]
    else:
        os.makedirs(CACHE_ROOT, exist_ok=True)
        cmd += [f"{cfg['host']}:{remote_cache}/{version}", CACHE_ROOT]
    print("Running:", " ".join(cmd))
    subprocess.run(cmd, check=True)


def fetch_zenodo_cache():
    if CACHE_ZENODO_DOI is None:
        raise NotImplementedError(
            "The Zenodo record with the cache is not yet published. "
            "Use '--source cluster', or '--source zenodo --raw' and build the cache "
            "with 'python build_cache.py' in analysis/.")
    download_zenodo(CACHE_ZENODO_DOI, {"cache": CACHE_ROOT})


def fetch_zenodo_raw():
    download_zenodo(RAW_ZENODO_DOI, {
        "remind_runs": os.path.join("data", "remind_runs"),
        "pathways_output": os.path.join("analysis", "output"),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--source", choices=["cluster", "zenodo"], required=True)
    parser.add_argument("--version", default=None,
                        help="Cluster only: cache version to copy (e.g. v11). Default: all versions.")
    parser.add_argument("--raw", action="store_true",
                        help="Zenodo only: download raw data instead of the cache.")
    args = parser.parse_args()

    if args.source == "cluster":
        if args.raw:
            parser.error("--raw is only available with --source zenodo.")
        fetch_cluster(args.version)
    elif args.raw:
        fetch_zenodo_raw()
    else:
        fetch_zenodo_cache()

    if not args.raw and os.path.isdir(CACHE_ROOT):
        versions = sorted(d for d in os.listdir(CACHE_ROOT)
                          if os.path.isfile(os.path.join(CACHE_ROOT, d, "manifest.json")))
        print(f"Cache versions available in {CACHE_ROOT}: {versions}")


if __name__ == "__main__":
    main()
