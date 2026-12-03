"""SI figure: REMIND final energy demand by sector."""
from matplotlib.patches import Patch

from plots.common import *

FEVARS = {
    "Buildings": "FE|++|Buildings",
    "Industry": "FE|++|Industry",
    "Transport - Pass": "FE|Transport|Pass",
    "Transport - Freight": "FE|Transport|Freight",
    "CDR": "FE|++|CDR",
}


def make(version):
    scendata, some_scens = remind(version)
    FEvar2color = {v: basecolors[k] for k, v in FEVARS.items()}

    pdata = scendata[scendata["Variable"].isin(FEVARS.values())].copy()
    pdata = pdata[pdata["Year"].isin(PLOTYEARS)]

    fig = stacked_area_figure(pdata, some_scens, FEVARS.values(), FEvar2color)

    handles = []
    for k, v in FEVARS.items():
        c = FEvar2color[v]
        handles.append(Patch(color=c, label=k))
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(1., 0.5))

    fig.supylabel("Final energy (EJ/yr)")
    fig.tight_layout()

    # numbers for the manuscript
    tables = {"FE_2050": scendata[scendata["Variable"] == "FE"].pivot(
        index="Year", columns="Scenario", values="Value").loc[2050][some_scens]}
    return fig, tables


if __name__ == "__main__":
    main(__spec__.name)
