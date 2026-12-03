"""Extended Data figure: all human health midpoints."""
from plots.common import *

MIDPOINTS = ["climate change",  "ionising radiation", "ozone depletion", "photochemical oxidant formation", "water use"]
SCALING = 1e-06
YLABEL = "Human health impact [mil. DALY]"


def make(version):
    return midpoints_figure(version, "human health", MIDPOINTS, SCALING, YLABEL), {}


if __name__ == "__main__":
    main(__spec__.name)
