"""SI figure: midpoint-endpoint schematic with climate change and energy resources faded out, and the
midpoints with substantial long-term contributions (toxicity, ionising radiation, eutrophication) split into
short-term and long-term parts (hatching as in main figure 2)."""
from plots.common import *
from plots.SI_midpoint_endpoint_mapping import mapping_figure
from plots.SI_midpoint_endpoint_mapping_faded import FADED

SPLIT_LT = ("human toxicity", "ionising radiation", "ecotoxicity", "eutrophication")


def make(version):
    fig, _ = mapping_figure(version, faded=FADED, split_lt=SPLIT_LT)
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
