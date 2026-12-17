"""SI figure: as SI_midpoint_endpoint_mapping_faded_lt, with the human health and ecosystem quality boxes
split into a short-term and a long-term box."""
from plots.common import *
from plots.SI_midpoint_endpoint_mapping import mapping_figure
from plots.SI_midpoint_endpoint_mapping_faded import FADED
from plots.SI_midpoint_endpoint_mapping_faded_lt import SPLIT_LT

SPLIT_ENDPOINTS = ("human health", "ecosystem quality")


def make(version):
    fig, _ = mapping_figure(version, faded=FADED, split_lt=SPLIT_LT, split_endpoints=SPLIT_ENDPOINTS)
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
