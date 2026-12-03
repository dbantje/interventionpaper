"""Extended Data figure: all ecosystem quality midpoints."""
from plots.common import *

MIDPOINTS = ["acidification", "climate change",  "ecotoxicity", "eutrophication", "photochemical oxidant formation",
             "water use"]
SCALING = 1e-03
YLABEL = "Species loss [thousands]"


def make(version):
    return midpoints_figure(version, "ecosystem quality", MIDPOINTS, SCALING, YLABEL), {}


if __name__ == "__main__":
    main(__spec__.name)
