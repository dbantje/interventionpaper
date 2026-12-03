"""Shared setup for the figure scripts in plots/.

Each figure module defines make(version) -> (fig, tables): the figure and a dict
{name: DataFrame/Series} of numbers used in the manuscript (may be empty).
Run the scripts with analysis/ as the working directory (cache/, config/, ../data/).
"""
import argparse
import contextlib
import copy
import functools
import os
import sys

HELPERS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helpers")
if HELPERS not in sys.path:
    sys.path.append(HELPERS)

from plotting_functions import *  # noqa: E402,F401,F403 (also provides pd, np, plt, Patch, string, textwrap)
from data_processing import *  # noqa: E402,F401,F403
import plotting_functions  # noqa: E402
from cache import load_dataset, load_frame, save_figure, remind_scenarios  # noqa: E402,F401

BASEYEAR = 2025
SCEN_YEAR = [
    f"NPi - {BASEYEAR}",
    "NPi - 2050",
    "1.5deg_base - 2050",
    "1.5deg_intervs - 2050",
]
TICKLABELS = [f"{str(BASEYEAR)}", "CP", "NZ", "NZ-SCI"]
LABELS = ["NPi", "1.5deg_base", "1.5deg_intervs"]

# endpoint lists used for the method groups (03a and 03b of the former notebooks)
ENDPOINTS_MAIN = ("ecosystem quality no LT", "ecosystem quality", "human health no LT", "human health",
                  "natural resources")
ENDPOINTS_ED = ENDPOINTS_MAIN + ("natural resources no LT",)

# REMIND scenarios behind CP, NZ and NZ-SCI
MAIN_RUNS = ["SSP2-NPi2025-no-interventions", "SSP2-PkBudg750-no-interventions",
             "SSP2-PkBudg750-all-interventions"]
REMIND_LABELS = ["CP", "NZ", "NZ-SCI"]
REMIND_COLORS = ["gray", "C0", "C2"]
PLOTYEARS = [2005, 2010, 2015, 2020, 2025, 2030, 2035, 2040, 2045, 2050]


def _copied(func):
    """lru_cache, but return deep copies so that figures cannot change each other's data."""
    cached = functools.lru_cache(maxsize=None)(func)

    @functools.wraps(func)
    def wrapper(*args):
        return copy.deepcopy(cached(*args))
    return wrapper


@contextlib.contextmanager
def units(endpoint=None, midpoint=None):
    """Temporarily update ENDPOINT2UNIT / MIDPOINT2UNIT of plotting_functions."""
    saved = (dict(plotting_functions.ENDPOINT2UNIT), dict(plotting_functions.MIDPOINT2UNIT))
    plotting_functions.ENDPOINT2UNIT.update(endpoint or {})
    plotting_functions.MIDPOINT2UNIT.update(midpoint or {})
    try:
        yield
    finally:
        for d, old in zip((plotting_functions.ENDPOINT2UNIT, plotting_functions.MIDPOINT2UNIT), saved):
            d.clear()
            d.update(old)


@_copied
def overview(version, endpoints=ENDPOINTS_MAIN):
    """(mgroups, columns_data, columns_errdata) of the main scenarios."""
    data = load_dataset("overview_main", version)
    errdata_harmonized = load_dataset("overview_MC", version)
    mgroups = get_endpoint_method_groups(data[LABELS[0]], list(endpoints))
    columns_data = get_columnsdata(data, SCEN_YEAR)
    columns_errdata = get_columnsdata(errdata_harmonized, SCEN_YEAR)
    return mgroups, columns_data, columns_errdata


@_copied
def metals(version):
    """(cdata_metals, cdata_metalsErr, allmetals)."""
    metaldata = load_dataset("metals", version)
    metaldataErr_harmonized = load_dataset("metals_MC", version)
    cdata_metals = get_columnsdata(metaldata, SCEN_YEAR, add_midpoints=False, add_metals=True)
    cdata_metalsErr = get_columnsdata(metaldataErr_harmonized, SCEN_YEAR, add_midpoints=False, add_metals=True)
    allmetals = cdata_metals["metal"].unique()
    return cdata_metals, cdata_metalsErr, allmetals


# --- individual interventions (waterfall figures) -----------------------------

FORWARD_SEQUENCE = [
    "1.5deg_base",
    "1stgenlimit",
    "lowbio",
    "lowbio+slag",
    "lowbio+waste",
    "lowbio+waste+copper",
    "lowbio+waste+copper+eff",
    "lowbio+waste+recycling",
    "lowbio+waste+recycling+shipping",
    "lowbio+waste+recycling+shipping+woodstoves",
    "1.5deg_intervs",
]

BACKWARD_SEQUENCE = [
    "1.5deg_base",
    "smelting",
    "smelting+woodstoves",
    "APcontrol",
    "APcontrol+otherrecycling",
    "APcontrol+otherrecycling+eff",
    "APcontrol+recycling",
    "APcontrol+recycling+tailings",
    "APcontrol+recycling+waste",
    "APcontrol+recycling+waste+purposelimit",
    "1.5deg_intervs",
]

INTERVENTIONNAMES = [
    "1st generation\nphaseout",
    "energy crop\nlimit",
    "slags\ntreatment",
    "tailings\ntreatment",
    "copper\nrecycling",
    "metal\nefficiency",
    "other\nrecycling",
    "shipping",
    "woodstoves",
    "smelting",
]


def reverse_dict(d):
    return dict(reversed(list(d.items())))


def get_ith_step(windex, i, reverse_steps=False):
    newindex = {}
    newindex["start"] = windex["start"]
    newindex["end"] = windex["end"]
    steps = {k: v[i:i+1] for k, v in windex["steps"].items()}
    if reverse_steps:
        steps = reverse_dict(steps)
    newindex["steps"] = steps

    return newindex


@_copied
def interventions(version):
    """(rdata_noCC, broad_indices, bundles) for the waterfall figures."""
    broad_indices, bundles = build_water_indices(
        FORWARD_SEQUENCE,
        BACKWARD_SEQUENCE,
        INTERVENTIONNAMES,
        {
            "biomass\nconstraints": 2,
            "waste\ntreatment": 2,
            "recycling and\nefficiency": 3,
            "air pollution\ncontrol": 3,
        },
        startname="NZ",
        endname="NZ-SCI",
    )
    needed_scens = set(FORWARD_SEQUENCE + BACKWARD_SEQUENCE)
    data2 = {k: v for k, v in load_dataset("interventions_2050", version).items() if k in needed_scens}
    missing = needed_scens - set(data2)
    if missing:
        raise KeyError(f"Scenarios missing in cache: {missing}")

    mgroups = overview(version)[0]
    methods = mgroups["human health"] + mgroups["ecosystem quality"]
    rdata = get_reductiondata(data2, methods, index=["scenario", "endpoint"], columns=["midpoint"])
    rdata_noCC = rdata.drop(columns="climate change")
    return rdata_noCC, broad_indices, bundles


def waterfall_figure(rdata_noCC, indices, bundles):
    reductions_waterfalls_new(
        rdata_noCC,
        indices,
        bundles,
        midpoint2hex_reordered,
        ["human health", "ecosystem quality"]
    )

    fig = plt.gcf()
    label_axes(fig.get_axes(), position=[-0.05, 1.05])
    return fig


# --- REMIND scenario data ------------------------------------------------------

@_copied
def remind(version):
    """(scendata, some_scens): REMIND World data and the REMIND scenarios behind CP, NZ, NZ-SCI."""
    scendata = load_frame("remind_world", version)
    some_scens = remind_scenarios(MAIN_RUNS, version)
    return scendata, some_scens


def pe_plotstyles():
    return pd.read_csv("config/PE_plotstyles.csv", sep=";").set_index("variable")


def pe_data(version):
    """Primary-energy data as plotted in SI_remind_primary_energy (also used for the difference figure)."""
    scendata, some_scens = remind(version)
    styles = pe_plotstyles()
    PEvars = styles.index
    pdata = scendata[scendata["Variable"].isin(PEvars)].copy()
    pdata = pdata[pdata["Year"].isin(PLOTYEARS)]
    return pdata, some_scens, styles


def stacked_area_figure(pdata, some_scens, variables, colors):
    """Three panels (CP, NZ, NZ-SCI) of stacked areas, as in the REMIND SI figures."""
    fig, axs = plt.subplots(1, 3, figsize=(6, 4), sharey=True)

    for i, scen in enumerate(some_scens):
        ax = axs.flat[i]
        sel = pdata[pdata["Scenario"] == scen].copy()
        pivot = sel.pivot(index="Year", columns="Variable", values="Value")[variables]
        pivot.plot.area(ax=ax, label=scen, color=colors, legend=False)
        ax.set_title(REMIND_LABELS[i])
        ax.set_xticks([2005, 2025, 2050])
        ax.grid()
    return fig


# --- running single modules -----------------------------------------------------

def main(module_name):
    """Command line for running one figure module alone: python -m plots.<name> --version V."""
    parser = argparse.ArgumentParser(description=f"Make figure {module_name.split('.')[-1]}.")
    parser.add_argument("--version", nargs="+", required=True)
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    import plot
    argv = ["--version", *args.version, "--only", module_name.split(".")[-1]]
    argv += ["--stats"] * args.stats + ["--show"] * args.show
    sys.exit(plot.main(argv))
