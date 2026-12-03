"""Figure 1: 2050 endpoint comparison with the main scenarios."""
from plots.common import *


def make(version):
    mgroups, columns_data, columns_errdata = overview(version)

    endpoints_plot = ["human health", "ecosystem quality"]
    p = 3.6
    detail_midpoints = ["particulate matter formation",
                        "human toxicity", "land use"]
    endpoint_scaling = {"human health": 1e-06, "ecosystem quality": 1e-03}
    midpoint_scaling = {"particulate matter formation": 1e-06, "human toxicity": 1e-06, "land use": 1e-03}

    with units(endpoint={"human health": "mil. DALY", "ecosystem quality": "species loss (thousands)"},
               midpoint={"particulate matter formation": "mil. DALY", "human toxicity": "mil. DALY",
                         "land use": "species loss (thousands)"}):
        fig = plt.figure(layout="constrained", figsize=(12, 8))
        subfigs = fig.subfigures(1, 2, wspace=0, width_ratios=[0.3, 0.7])

        ep_shares = endpoint_stackplots(columns_data, subfigs[0], endpoints_plot,
                                        mgroups, SCEN_YEAR, TICKLABELS, scalings=endpoint_scaling,
                                        errdata=columns_errdata, tickrotation=0, return_shares=True)
        mp_shares = midpoint_stackplots(columns_data, subfigs[1], detail_midpoints,
                                        SCEN_YEAR, TICKLABELS, errdata=columns_errdata,
                                        scalings=midpoint_scaling, p=p, legend_y_offset=-0.01,
                                        tickrotation=0, return_shares=True,
                                        )
    label_axes(fig.get_axes())

    # numbers for the manuscript
    tables = {}
    for ep in ep_shares:
        tables[f"CC_shares_{ep}"] = ep_shares[ep]["climate change"]
    for ep in ep_shares:
        nz_shares = ep_shares[ep].loc[SCEN_YEAR[2]]
        nz_shares_noCC = nz_shares.drop("climate change")
        tables[f"NZ_shares_noCC_{ep}"] = nz_shares_noCC.div(nz_shares_noCC.sum())
    pm = mp_shares["particulate matter formation"]["act_category"]
    tables["PM_act_category"] = pm
    tables["PM_industrial_heat"] = pm["industrial heat"]
    tables["PM_act_category_NZ"] = pm.loc["1.5deg_base - 2050"]
    tables["PM_road_and_electricity"] = pm[["road transport", "electricity production"]].sum(axis=1)
    return fig, tables


if __name__ == "__main__":
    main(__spec__.name)
