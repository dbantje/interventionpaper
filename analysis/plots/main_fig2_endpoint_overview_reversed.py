"""Figure 2 with reversed endpoint order (ecosystem quality first)."""
from plots.common import *
from plots import main_fig2_endpoint_overview


def make(version):
    return main_fig2_endpoint_overview.make(version, endpoints=ENDPOINT_ORDER[::-1])


if __name__ == "__main__":
    main(__spec__.name)
