"""SI figure: human health midpoints (without climate change) by demand region and impacted location (v11 on)."""
from plots.common import *


def make(version):
    return regional_figure(version, "human health"), {}


if __name__ == "__main__":
    main(__spec__.name)
