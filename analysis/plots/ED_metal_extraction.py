"""Extended Data figure: metal extraction by sector, with MC uncertainty and 2025 global production."""
from matplotlib.lines import Line2D

from plots.common import *

REFERENCE_PRODUCTION = "../data/misc/commodities_production_2025.csv"


def make(version):
    cdata_metals, cdata_metalsErr, allmetals = metals(version)
    refdata = pd.read_csv(REFERENCE_PRODUCTION).set_index("Metal")["Value"]

    ncols = 4
    nrows = int(np.ceil(len(allmetals) / ncols))

    fig, axs = plt.subplots(nrows, ncols, figsize=(12, 8), sharex=True)

    for i, metal in enumerate(allmetals):
        ax = axs.flat[i]
        ax.set_title(metal)
        sel = cdata_metals[cdata_metals["metal"] == metal].groupby(
            ["scenario-year", "sector"]
        )["value"].sum().reset_index()
        selErr = cdata_metalsErr[cdata_metalsErr["metal"] == metal].pivot(
            index="scenario-year", columns="sample index", values="value").loc[SCEN_YEAR]
        distributions = selErr.T.values * 1e-06
        pdata = sel.pivot(index="scenario-year", columns="sector", values="value").loc[SCEN_YEAR] * 1e-06

        many_one_barplot(pdata, ax, basecolors, TICKLABELS, distributions=distributions)
        ax.axhline(refdata[metal], color="black", linestyle="--", lw=1, zorder=0)

    h, l = axs.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper left", ncol=3, bbox_to_anchor=(0.1, -0.01))

    fig.legend(handles=[Line2D([0], [0], color="black", linestyle="--", lw=1)],
               labels=["2025 global production\n(U.S. geological survey)"], title="Reference",
               loc="upper left", ncol=3, bbox_to_anchor=(0.6, -0.01))

    fig.supylabel("Metal extraction [kt / yr]")
    plt.tight_layout()
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
