"""SI figure: difference in primary energy production between NZ-SCI and NZ."""
from matplotlib.patches import Patch

from plots.common import *


def make(version):
    pdata, some_scens, pe_plotstyles = pe_data(version)
    PEvars = pe_plotstyles.index
    colors = pe_plotstyles["color"].to_dict()

    sel = pdata[pdata["Year"] >= 2030].set_index(["Scenario", "Variable", "Year"])["Value"]
    diff = sel.loc[some_scens[2]] - sel.loc[some_scens[1]]
    diff = diff.unstack("Variable")

    fig = plt.figure(figsize=(6, 4))
    ax = plt.gca()
    diff.plot.bar(stacked=True, ax=ax, color=colors, legend=False)
    ax.axhline(y=0, color="black", alpha=0.7)
    plt.grid()
    ax.set_ylabel("Difference in primary energy (EJ/yr)")
    fig.suptitle("Difference between NZ-SCI and NZ scenarios")

    handles = []
    for v in PEvars:
        c = colors[v]
        lbl = pe_plotstyles.loc[v, "label"]
        handles.append(Patch(color=c, label=lbl))
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(0.9, 0.5))
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
