"""SI figure: waterfall of the interventions, forward sequence only."""
from plots.common import *


def make(version):
    rdata_noCC, broad_indices, bundles = interventions(version)
    broad_indices_fw = get_ith_step(broad_indices, 0)
    bundles_fw = {k: get_ith_step(v, 0) for k, v in bundles.items()}
    return waterfall_figure(rdata_noCC, broad_indices_fw, bundles_fw), {}


if __name__ == "__main__":
    main(__spec__.name)
