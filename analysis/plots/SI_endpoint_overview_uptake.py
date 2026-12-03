"""SI figure: layout of main figure 2, comparing NZ with NZ-SCI at low, central and high uptake (v11 on)."""
from plots.common import *


def make(version):
    fig, _, _ = endpoint_overview_figure(version, UPTAKE_SCEN_YEAR, UPTAKE_TICKLABELS)
    uptake_style(fig, small_ticks=True)
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
