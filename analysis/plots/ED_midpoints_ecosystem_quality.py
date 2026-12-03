"""Extended Data figure: all ecosystem quality midpoints."""
from plots.common import *

MIDPOINTS = ["acidification", "climate change",  "ecotoxicity", "eutrophication", "photochemical oxidant formation", "water use"]


def make(version):
    mgroups, columns_data, columns_errdata = overview(version, ENDPOINTS_ED)

    ic_filter = ["endpoint", "ecosystem quality"]
    ic_mask = ["total"]
    p = 4
    scalings = {mp: 1e-03 for mp in MIDPOINTS}

    fig = plt.figure(figsize=(12, 13))
    midpoint_stackplots(columns_data, fig, MIDPOINTS,
                        SCEN_YEAR, TICKLABELS, errdata=columns_errdata, fallback_unit=None, p=p,
                        ic_filter=ic_filter, ic_mask=ic_mask, legend_y_offset=0.04, scalings=scalings,
                        legend_lw=30, tickrotation=0)
    label_axes(fig.get_axes())
    fig.supylabel("Species loss [thousands]")
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
