"""SI figure: REMIND primary energy production by carrier."""
from matplotlib.patches import Patch

from plots.common import *


def make(version):
    pdata, some_scens, pe_plotstyles = pe_data(version)
    PEvars = pe_plotstyles.index
    colors = pe_plotstyles["color"].to_dict()

    fig = stacked_area_figure(pdata, some_scens, PEvars, colors)

    handles = []
    for v in PEvars:
        c = colors[v]
        lbl = pe_plotstyles.loc[v, "label"]
        handles.append(Patch(color=c, label=lbl))
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(1., 0.5))

    fig.supylabel("Primary energy (EJ/yr)")
    fig.tight_layout()
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
