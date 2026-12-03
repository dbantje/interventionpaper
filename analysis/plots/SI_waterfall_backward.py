"""SI figure: waterfall of the interventions, backward sequence only."""
from plots.common import *


def make(version):
    rdata_noCC, broad_indices, bundles = interventions(version)
    broad_indices_bw = get_ith_step(broad_indices, 1, reverse_steps=True)
    bundles_bw = {k: get_ith_step(v, 1, reverse_steps=True) for k, v in bundles.items()}
    bundles_bw = reverse_dict(bundles_bw)
    return waterfall_figure(rdata_noCC, broad_indices_bw, bundles_bw), {}


if __name__ == "__main__":
    main(__spec__.name)
