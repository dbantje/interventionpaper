"""SI figure: REMIND population and GDP."""
from plots.common import *


def make(version):
    scendata, some_scens = remind(version)
    labels = REMIND_LABELS
    lbl2color = dict(zip(REMIND_LABELS, REMIND_COLORS))

    fig, axs = plt.subplots(nrows=1, ncols=2, sharex=True, sharey=False, figsize=(7, 4))

    ax = axs[0]
    ax.set_title("Population")
    pdata = scendata.loc[scendata["Variable"] == "Population"].pivot(
        index="Year", columns="Scenario", values="Value"
    )[some_scens]
    pdata = pdata[pdata.index.isin(PLOTYEARS)]
    pdata.columns = labels
    pdata = pdata / 1e03
    ax.set_ylabel("Population [billion]")
    pdata.plot.line(ax=ax, color=lbl2color)
    ax.grid()

    ax = axs[1]
    ax.set_title("GDP")
    pdata = scendata.loc[scendata["Variable"] == "GDP|PPP"].pivot(
        index="Year", columns="Scenario", values="Value"
    )[some_scens]
    pdata = pdata[pdata.index.isin(PLOTYEARS)]
    pdata = pdata / 1e03
    pdata.columns = labels
    ax.set_ylabel("GDP [trillion USD2017]")
    pdata.plot.line(ax=ax, color=lbl2color)
    ax.grid()

    fig.tight_layout()
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
