"""Figure 3 with reversed endpoint order (ecosystem quality first)."""
from plots.common import *
from plots import main_fig3_waterfall_interventions


def make(version):
    return main_fig3_waterfall_interventions.make(version, endpoints=ENDPOINT_ORDER[::-1])


if __name__ == "__main__":
    main(__spec__.name)
