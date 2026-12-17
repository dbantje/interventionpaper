"""Figure 3: waterfall of the reductions by individual interventions."""
from plots.common import *


def make(version, endpoints=ENDPOINT_ORDER):
    rdata_noCC, broad_indices, bundles = interventions(version)
    return waterfall_figure(rdata_noCC, broad_indices, bundles, endpoints=endpoints), {}


if __name__ == "__main__":
    main(__spec__.name)
