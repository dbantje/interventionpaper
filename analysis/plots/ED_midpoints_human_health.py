"""Extended Data figure: all human health midpoints."""
from plots.common import *

MIDPOINTS = ["climate change",  "ionising radiation", "ozone depletion", "photochemical oxidant formation", "water use"]


def make(version):
    mgroups, columns_data, columns_errdata = overview(version, ENDPOINTS_ED)

    ic_filter = ["endpoint", "human health"]
    ic_mask = ["total"]
    p = 4
    scalings = {mp: 1e-06 for mp in MIDPOINTS}

    fig = plt.figure(figsize=(12, 13))
    midpoint_stackplots(columns_data, fig, MIDPOINTS,
                        SCEN_YEAR, TICKLABELS, errdata=columns_errdata, fallback_unit=None, p=p,
                        ic_filter=ic_filter, ic_mask=ic_mask, legend_y_offset=0.04, scalings=scalings,
                        legend_lw=30, tickrotation=0)
    label_axes(fig.get_axes())
    fig.supylabel("Human health impact [mil. DALY]")
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
