"""Make the figures from the cache (step 03). Run with analysis/ as working directory.

    python plot.py --version v11                     # all figures
    python plot.py --version v11 --group main        # groups: main, ed, si
    python plot.py --version v11 --only main_fig1_stemplot ED_metal_extraction
    python plot.py --version v10 v11 --stats         # several versions; manuscript numbers too
    python plot.py --list

Figures are saved as figures/<name>_<version>.png (helpers/cache.py: save_figure).
With --stats, the manuscript numbers of each figure are printed and written to
figures/stats/<figure>_<table>_<version>.csv. One module per figure in plots/.
"""
import argparse
import os
import re
import sys
import traceback

import plots

STATS_DIR = os.path.join("figures", "stats")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Make the figures from the cache.")
    parser.add_argument("--version", nargs="+", help="Cache version(s), e.g. v10 v11.")
    sel = parser.add_mutually_exclusive_group()
    sel.add_argument("--group", nargs="+", choices=list(plots.GROUPS), help="Figure groups to make.")
    sel.add_argument("--only", nargs="+", metavar="FIGURE", help="Figures to make (see --list).")
    parser.add_argument("--stats", action="store_true",
                        help=f"Print the manuscript numbers and write them to {STATS_DIR}/.")
    parser.add_argument("--show", action="store_true", help="Show the figures interactively.")
    parser.add_argument("--list", action="store_true", help="List figures and groups, then exit.")
    args = parser.parse_args(argv)
    if not args.list and not args.version:
        parser.error("--version is required (unless --list).")
    return args


def selected_figures(args):
    if args.only:
        unknown = [f for f in args.only if f not in plots.FIGURES]
        if unknown:
            raise SystemExit(f"Unknown figures {unknown}. Available: {plots.FIGURES}")
        return args.only
    if args.group:
        return [f for g in args.group for f in plots.GROUPS[g]]
    return plots.FIGURES


def write_tables(name, tables, version):
    import pandas as pd

    os.makedirs(STATS_DIR, exist_ok=True)
    for tname, table in tables.items():
        with pd.option_context("display.max_rows", 200, "display.max_columns", 50, "display.width", 200):
            print(f"\n--- {name}: {tname} ({version})\n{table}")
        fname = re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{name}_{tname}_{version}") + ".csv"
        table.to_csv(os.path.join(STATS_DIR, fname))


def main(argv=None):
    args = parse_args(argv)
    if args.list:
        for group, names in plots.GROUPS.items():
            print(f"{group}: {' '.join(names)}")
        return 0

    import matplotlib
    if not args.show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from plots.common import save_figure

    failed = []
    for version in args.version:
        for name in selected_figures(args):
            try:
                fig, tables = plots.load(name).make(version)
                save_figure(fig, name, version)
                print(f"{version}: {name}")
                if args.stats and tables:
                    write_tables(name, tables, version)
            except Exception:
                failed.append(f"{version}: {name}")
                print(f"{version}: {name} FAILED", file=sys.stderr)
                traceback.print_exc()
            finally:
                if args.show:
                    plt.show()
                plt.close("all")

    if failed:
        print(f"\n{len(failed)} figure(s) failed: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
