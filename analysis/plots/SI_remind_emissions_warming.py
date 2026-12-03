"""SI figure: REMIND CO2 emissions and global warming (MAGICC7)."""
from plots.common import *


def make(version):
    scendata, some_scens = remind(version)
    labels = REMIND_LABELS
    lbl2color = dict(zip(REMIND_LABELS, REMIND_COLORS))

    fig, axs = plt.subplots(nrows=1, ncols=2, sharex=True, sharey=False, figsize=(8, 5))

    ax = axs[0]
    ax.set_title("Global CO2 emissions")
    pdata = scendata.loc[scendata["Variable"] == "Emi|CO2"].pivot(
        index="Year", columns="Scenario", values="Value")[some_scens]
    pdata.columns = labels
    pdata = pdata / 1e03
    ax.set_ylabel("Emissions (Gt CO2 / yr)")
    ax.axhline(y=0, alpha=0.7, color="black")
    pdata.plot.line(ax=ax, color=lbl2color)
    ax.set_xticks([2005, 2025, 2050, 2100])
    ax.grid()

    tempvars = [f"MAGICC7 AR6|Surface Temperature (GSAT)|{p:.1f}th Percentile" for p in [25, 50, 75]]
    ax = axs[1]
    ax.set_title("Global warming")
    pdata = scendata.loc[scendata["Variable"].isin(tempvars)].pivot(
        index=["Variable", "Year"], columns="Scenario", values="Value")[some_scens]
    ax.set_ylabel("GSAT (°C)")
    pdata.columns = labels
    pdata.loc[tempvars[1]].plot.line(ax=ax, color=lbl2color)
    ax.set_xticks([2005, 2025, 2050, 2100])
    ax.grid()
    for i, scen in enumerate(pdata.columns):
        color = lbl2color[scen]
        lower = pdata.loc[tempvars[0]][scen]
        upper = pdata.loc[tempvars[2]][scen]
        ax.fill_between(lower.index, lower.values, upper.values, color=color, alpha=0.2)

    fig.tight_layout()
    return fig, {}


if __name__ == "__main__":
    main(__spec__.name)
