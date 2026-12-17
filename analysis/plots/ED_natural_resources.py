"""Extended Data figure: natural resources (endpoint and energy/material resources midpoints)."""
from plots.common import *


def make(version):
    mgroups, columns_data, columns_errdata = overview(version, ENDPOINTS_ED)

    endpoints_plot = ["natural resources"]
    p = 4
    detail_midpoints = ["energy resources", "material resources"]
    endpoint_scaling = {"natural resources": 1e-12}
    midpoint_scaling = {mp: 1e-12 for mp in detail_midpoints}

    with units(endpoint={"natural resources": "trillion USD2013"},
               midpoint={mp: "trillion USD2013" for mp in detail_midpoints}):
        fig = plt.figure(layout="constrained", figsize=(10, 6))
        # space between the parts: the y-label of panel d (wide tick labels 0.000-0.150) extends to the left
        subfigs = fig.subfigures(1, 2, wspace=0.04, width_ratios=[0.3, 0.7])

        endpoint_stackplots(columns_data, subfigs[0], endpoints_plot,
                            mgroups, SCEN_YEAR, TICKLABELS, errdata=columns_errdata,
                            scalings=endpoint_scaling, tickrotation=0)
        midpoint_stackplots(columns_data, subfigs[1], detail_midpoints,
                            SCEN_YEAR, TICKLABELS, cols=["sector", "act_category"], errdata=columns_errdata, p=p,
                            legend_y_offset=-0.01, scalings=midpoint_scaling, tickrotation=0,
                            fallback_unit="USD2013")
    label_panels(fig.get_axes())
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
