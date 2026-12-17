"""SI figure: midpoint-endpoint schematic with climate change and energy resources faded out."""
from plots.common import *
from plots.SI_midpoint_endpoint_mapping import mapping_figure

FADED = ("climate change", "energy resources")


def make(version):
    fig, _ = mapping_figure(version, faded=FADED)
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
