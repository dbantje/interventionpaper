"""Figure 2: 2050 endpoint comparison with the main scenarios."""
from plots.common import *


def make(version, endpoints=ENDPOINT_ORDER):
    fig, ep_shares, mp_shares = endpoint_overview_figure(version, SCEN_YEAR, TICKLABELS, endpoints=endpoints)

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
