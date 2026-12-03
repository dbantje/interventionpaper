"""SI figure: REMIND biomass production by type."""
from matplotlib.patches import Patch

from plots.common import *

BIOPROD_COLORS = {
    "PE|Production|Biomass|+|1st Generation": "#ffcc00",
    "PE|Production|Biomass|Lignocellulosic|+|Energy Crops": "#005900",
    "PE|Production|Biomass|Lignocellulosic|+|Residues": "#aa6204",
}


def make(version):
    scendata, some_scens = remind(version)
    biovars = list(BIOPROD_COLORS.keys())
    pdata = scendata[scendata["Variable"].isin(biovars)].copy()
    pdata = pdata[pdata["Year"].isin(PLOTYEARS)]

    fig = stacked_area_figure(pdata, some_scens, biovars, BIOPROD_COLORS)

    handles = []
    for v, c in BIOPROD_COLORS.items():
        lbl = v.split("|")[-1]
        handles.append(Patch(color=c, label=lbl))
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(1., 0.5))

    fig.supylabel("Biomass production (EJ/yr)")
    fig.tight_layout()

    # numbers for the manuscript
    tables = {"energy_crops_2050": pdata.set_index(["Scenario", "Year", "Variable"]).loc[
        :, 2050, "PE|Production|Biomass|Lignocellulosic|+|Energy Crops"
    ]}
    return fig, tables


if __name__ == "__main__":
    main(__spec__.name)
