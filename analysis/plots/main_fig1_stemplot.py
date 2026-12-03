"""Figure 1: stem plots of endpoint and midpoint changes in 2050 relative to the base year."""
from matplotlib.patches import Patch

from plots.common import *


def make(version):
    mgroups, columns_data, columns_errdata = overview(version)

    endpoints = ["human health", "ecosystem quality", "natural resources"]
    height_ratios = [0.2, 0.8]
    labels = ["CP", "NZ", "NZ-SCI"]
    colors = ["gray", "C0", "C2"]

    fig, axs = plt.subplots(2, 1, sharex=True, height_ratios=height_ratios, figsize=(6, 8))

    dflist = []
    for ep in endpoints:
        mgroup = mgroups[ep]
        sel = columns_data[columns_data["impact_category"].isin(mgroup)]
        df = sel.groupby(["scenario-year", "midpoint"])["value"].sum().reset_index()
        df["endpoint"] = ep
        df["midpoint-endpoint"] = df["midpoint"] + " (" + df["endpoint"] + ")"
        dflist.append(df)
    sdata = pd.concat(dflist).set_index(["scenario-year"])

    dflist = []
    for ep in endpoints:
        mgroup = mgroups[ep]
        sel = columns_errdata[columns_errdata["impact_category"].isin(mgroup)]
        df = sel.groupby(["scenario-year", "midpoint", "sample index"])["value"].sum().reset_index()
        df["endpoint"] = ep
        df["midpoint-endpoint"] = df["midpoint"] + " (" + df["endpoint"] + ")"
        dflist.append(df)
    sdata_err = pd.concat(dflist).set_index("scenario-year")

    ax = axs[0]
    make_stemplot(sdata, ax, SCEN_YEAR, errdata=sdata_err, idx="endpoint", labels=labels,
                  sortlabel="NZ", colors=colors,
                  plot_reduction=True, reduction_base="CP", reduction_target="NZ", reduction_offset=0.3,
                  color_by_endpoints="box", logscale=True)
    ax.margins(y=0.4)
    handles = []
    for lbl, c in zip(labels, colors):
        handles.append(Patch(color=c, label=lbl))
    ax.legend(handles=handles, loc="upper right")
    ax.set_title("Endpoint")

    ax = axs[1]
    make_stemplot(sdata, ax, SCEN_YEAR, errdata=sdata_err, idx="midpoint", labels=labels, sortlabel="NZ",
                  plot_reduction=True, reduction_base="CP", reduction_target="NZ", reduction_offset=0.3,
                  color_by_endpoints="bracket", logscale=True, bracket_offset=0.35, patch_width=0.05, alpha=0.5)
    ax.set_title("Midpoint")
    ax.set_yticks(ax.get_yticks(), [textwrap.fill(t.get_text(), 20) for t in ax.get_yticklabels()])
    ax.set_xticks([0.1, 0.2, 0.5, 1, 2, 5])

    fig.supxlabel(f"Impacts in 2050, relative to {BASEYEAR}")

    ax_annotate = axs[1]
    ax_annotate.annotate("(Co-)benefits", xy=(1.5, 10), xytext=(2.5, 10), va="center", clip_on=False,
                         arrowprops=dict(arrowstyle='-[, widthB=8.5, lengthB=1', color="black", lw=0.8, alpha=0.7))
    ax_annotate.annotate("Tradeoffs", xy=(0.45, 3.5), xytext=(0.2, 3.5), va="center", ha="right", clip_on=False,
                         arrowprops=dict(arrowstyle='-[, widthB=6.5, lengthB=1', color="black", lw=0.8, alpha=0.7))

    label_axes(fig.get_axes(), position=[-0.05, 1.05])

    # numbers for the manuscript
    tables = {
        "endpoint_reductions": 1 - get_stemdata(sdata, "endpoint", SCEN_YEAR, labels, sortlabel="NZ"),
        "midpoint_changes_percent": (get_stemdata(sdata, "midpoint", SCEN_YEAR, labels, sortlabel="NZ") - 1) * 100,
    }
    materials = get_stemdata(sdata, "midpoint", SCEN_YEAR, labels, sortlabel="NZ").loc["material resources"]
    tables["material_resources_rel_CP"] = materials.div(materials["CP"], axis=0)
    return fig, tables


if __name__ == "__main__":
    main(__spec__.name)
