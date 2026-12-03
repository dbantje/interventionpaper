"""SI figure: layout of ED_midpoints_human_health, comparing NZ with NZ-SCI at low, central and high uptake (v11 on)."""
from plots.common import *
from plots.ED_midpoints_human_health import MIDPOINTS, SCALING, YLABEL


def make(version):
    fig = midpoints_figure(version, "human health", MIDPOINTS, SCALING, YLABEL, UPTAKE_SCEN_YEAR, UPTAKE_TICKLABELS)
    uptake_style(fig)
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
