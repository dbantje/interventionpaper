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


def label_panels(axes, offset=(-6, 6), fontsize=12, **kwargs):
    """Panel letters just above the top-left corner of each axes, at a fixed distance in points.
    Unlike label_axes (axes fractions), the distance does not depend on the panel size, so the letters
    stay clear of the tick labels and of the panel above."""
    for i, ax in enumerate(axes):
        ax.annotate(string.ascii_lowercase[i], xy=(0, 1), xycoords="axes fraction", xytext=offset,
                    textcoords="offset points", fontsize=fontsize, fontweight="bold", ha="right", va="bottom",
                    **kwargs)


@_copied
def overview(version, endpoints=ENDPOINTS_MAIN, scen_year=tuple(SCEN_YEAR)):
    """(mgroups, columns_data, columns_errdata) of the given scenario-years ('<label> - <year>')."""
    data = load_dataset("overview_main", version)
    errdata_harmonized = load_dataset("overview_MC", version)
    for name, ddict in (("overview_main", data), ("overview_MC", errdata_harmonized)):
        missing = sorted({" - ".join(sy.split(" - ")[:-1]) for sy in scen_year} - set(ddict))
        if missing:
            raise KeyError(f"Labels {missing} not in dataset {name} of version {version} "
                           "(the -low/-high variants are available from v11 on).")
    mgroups = get_endpoint_method_groups(data[LABELS[0]], list(endpoints))
    columns_data = get_columnsdata(data, list(scen_year))
    columns_errdata = get_columnsdata(errdata_harmonized, list(scen_year))
    return mgroups, columns_data, columns_errdata


ENDPOINT_ORDER = ("human health", "ecosystem quality")
DETAIL_MIDPOINTS = {"human health": ["particulate matter formation", "human toxicity"],
                    "ecosystem quality": ["land use"]}


def endpoint_overview_figure(version, scen_year, ticklabels, tickrotation=0, endpoints=ENDPOINT_ORDER):
    """Layout of main figure 2: endpoints by midpoint (left), PM / human toxicity / land use in detail (right).
    `endpoints` sets the order of the endpoints (rows on the left, detail midpoints on the right).
    Returns (fig, ep_shares, mp_shares)."""
    mgroups, columns_data, columns_errdata = overview(version, ENDPOINTS_MAIN, tuple(scen_year))

    endpoints_plot = list(endpoints)
    p = 3.6
    detail_midpoints = [mp for ep in endpoints_plot for mp in DETAIL_MIDPOINTS[ep]]
    endpoint_scaling = {"human health": 1e-06, "ecosystem quality": 1e-03}
    midpoint_scaling = {"particulate matter formation": 1e-06, "human toxicity": 1e-06, "land use": 1e-03}

    with units(endpoint={"human health": "mil. DALY", "ecosystem quality": "species loss (thousands)"},
               midpoint={"particulate matter formation": "mil. DALY", "human toxicity": "mil. DALY",
                         "land use": "species loss (thousands)"}):
        fig = plt.figure(layout="constrained", figsize=(12, 8))
        subfigs = fig.subfigures(1, 2, wspace=0, width_ratios=[0.3, 0.7])

        ep_shares = endpoint_stackplots(columns_data, subfigs[0], endpoints_plot,
                                        mgroups, scen_year, ticklabels, scalings=endpoint_scaling,
                                        errdata=columns_errdata, tickrotation=tickrotation, return_shares=True)
        mp_shares = midpoint_stackplots(columns_data, subfigs[1], detail_midpoints,
                                        scen_year, ticklabels, errdata=columns_errdata,
                                        scalings=midpoint_scaling, p=p, legend_y_offset=-0.01,
                                        tickrotation=tickrotation, return_shares=True,
                                        )
    label_panels(fig.get_axes())
    return fig, ep_shares, mp_shares


@_copied
def metals(version):
    """(cdata_metals, cdata_metalsErr, allmetals)."""
    metaldata = load_dataset("metals", version)
    metaldataErr_harmonized = load_dataset("metals_MC", version)
    cdata_metals = get_columnsdata(metaldata, SCEN_YEAR, add_midpoints=False, add_metals=True)
    cdata_metalsErr = get_columnsdata(metaldataErr_harmonized, SCEN_YEAR, add_midpoints=False, add_metals=True)
    allmetals = cdata_metals["metal"].unique()
    return cdata_metals, cdata_metalsErr, allmetals


# NZ and NZ-SCI with low, central and high uptake (labels -low/-high exist from v11 on)
UPTAKE_SCEN_YEAR = [
    "1.5deg_base - 2050",
    "1.5deg_intervs-low - 2050",
    "1.5deg_intervs - 2050",
    "1.5deg_intervs-high - 2050",
]
UPTAKE_TICKLABELS = ["NZ", "low", "central", "high"]
UPTAKE_TITLE = "Impacts in 2050: NZ, and NZ-SCI with low, central and high uptake of the interventions"


def uptake_style(fig, small_ticks=False):
    """Explanatory title for the uptake variants; optionally smaller x tick labels (narrow panels)."""
    if small_ticks:
        for ax in fig.get_axes():
            ax.tick_params(axis="x", labelsize=8)
    if fig.get_layout_engine() is None:
        # without constrained layout, place the title just above the top panels
        top = max(ax.get_position().y1 for ax in fig.get_axes())
        fig.suptitle(UPTAKE_TITLE, y=top + 0.035)
    else:
        fig.suptitle(UPTAKE_TITLE)


def midpoints_figure(version, endpoint, midpoints, scaling, ylabel, scen_year=SCEN_YEAR, ticklabels=TICKLABELS):
    """Layout of the ED midpoint figures: all given midpoints of one endpoint by temporal scope,
    sector and activity category."""
    mgroups, columns_data, columns_errdata = overview(version, ENDPOINTS_ED, tuple(scen_year))

    ic_filter = ["endpoint", endpoint]
    ic_mask = ["total"]
    p = 4
    scalings = {mp: scaling for mp in midpoints}

    fig = plt.figure(figsize=(12, 13))
    midpoint_stackplots(columns_data, fig, midpoints,
                        scen_year, ticklabels, errdata=columns_errdata, fallback_unit=None, p=p,
                        ic_filter=ic_filter, ic_mask=ic_mask, legend_y_offset=0.04, scalings=scalings,
                        legend_lw=30, tickrotation=0)
    # midpoint names on the left column: line breaks, and aligned although the tick labels differ in width
    left_axes = [ax for ax in fig.get_axes() if ax.get_subplotspec().colspan.start == 0]
    for ax in left_axes:
        ax.set_ylabel("\n".join(textwrap.fill(line, 20) for line in ax.get_ylabel().split("\n")))
    fig.align_ylabels(left_axes)
    fig.subplots_adjust(hspace=0.35)  # room for the panel letters between the rows
    label_panels(fig.get_axes())
    fig.supylabel(ylabel)
    return fig


# --- regionalized results (dataset "regional", v11 on) ------------------------

@_copied
def regional(version, scen_year=tuple(SCEN_YEAR)):
    """(mgroups, columns_data) of the regionalized results; columns 'region' (demand region) and
    'IAM location' (REMIND region of the impact, or World)."""
    data = load_dataset("regional", version)
    mgroups = get_endpoint_method_groups(data[LABELS[0]], list(ENDPOINTS_MAIN))
    columns_data = get_columnsdata(data, list(scen_year))
    return mgroups, columns_data


def regional_figure(version, endpoint, scen_year=SCEN_YEAR, ticklabels=TICKLABELS):
    """Midpoints of one endpoint by demand region (left) and impacted location (right), relative to the
    total of the first scenario-year (as in dev/test_geomapping.ipynb). Climate change is shown as positive
    and negative emissions, both relative to the positive emissions of the first scenario-year; its impacted
    location (and that of ozone depletion) is World."""
    mgroups, columns_data = regional(version, tuple(scen_year))
    if "part" not in columns_data.columns:
        raise KeyError(f"The regional dataset of version {version} has no column 'part' (climate change split "
                       "into positive and negative emissions); rebuild it with the current build_cache.py.")
    sel = columns_data[columns_data["impact_category"].isin(mgroups[endpoint])].copy()
    # climate change as two midpoints: positive and negative emissions
    is_split = sel["part"] != "total"
    sel.loc[is_split, "midpoint"] = sel.loc[is_split, "midpoint"] + " (" + sel.loc[is_split, "part"] + " emissions)"
    sel = sel.groupby(["scenario-year", "IAM location", "region", "midpoint"])["value"].sum().reset_index()

    cmap = plt.get_cmap("tab20")
    region2color = {regi: cmap.colors[i] for i, regi in enumerate(sel["region"].unique())}
    region2color["World"] = "lightgray"

    # alphabetical, with positive before negative emissions
    midpoints = sorted(sel["midpoint"].unique(),
                       key=lambda m: m.replace("(positive emissions)", "(0)").replace("(negative emissions)", "(1)"))
    n = len(midpoints)
    fig, axs = plt.subplots(n, 2, figsize=(10, 2.6 * n), sharex=True, sharey="row", squeeze=False)
    # reference: total of the first scenario-year; for negative emissions that of the positive emissions
    # (negative emissions are close to zero in 2025)
    first = sel[sel["scenario-year"] == scen_year[0]].groupby("midpoint")["value"].sum()
    reference = {mp: first[mp.replace("(negative emissions)", "(positive emissions)")] for mp in midpoints}
    for i, mp in enumerate(midpoints):
        sel2 = sel[sel["midpoint"] == mp]
        for j, (col, title) in enumerate([("region", "by demand region"), ("IAM location", "by impacted location")]):
            ax = axs[i, j]
            bardata = sel2.groupby(["scenario-year", col])["value"].sum().unstack().loc[list(scen_year)]
            bardata = bardata.div(reference[mp])
            many_one_barplot(bardata, ax, region2color, ticklabels)
            if i == 0:
                ax.set_title(title)
        axs[i, 0].set_ylabel(textwrap.fill(mp, 20))

    handles = [Patch(color=c, label=regi) for regi, c in region2color.items()]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.0, 0.9), title="REMIND region")
    fig.supylabel(f"{endpoint.capitalize()} impact, relative to the total in {ticklabels[0]}")
    fig.tight_layout(h_pad=2.5)
    label_panels(fig.get_axes())
    return fig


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


def waterfall_figure(rdata_noCC, indices, bundles, endpoints=ENDPOINT_ORDER):
    reductions_waterfalls_new(
        rdata_noCC,
        indices,
        bundles,
        midpoint2hex_reordered,
        list(endpoints)
    )

    fig = plt.gcf()
    label_panels(fig.get_axes())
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
