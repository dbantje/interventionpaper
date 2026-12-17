"""SI figure: schematic of how the ReCiPe 2016 midpoints (left) map to the endpoints (right). No data plotted.

The links are taken from the impact categories of the cached overview results
('<method> - <endpoint> - <midpoint>...'); midpoint colours as in the stack plots (midpoint2hex),
endpoint colours as in main figure 1 (endpoint_colors).
"""
import matplotlib.colors as mcolors
from matplotlib.patches import FancyBboxPatch, Rectangle

from plots.common import *

ENDPOINTS = ["human health", "ecosystem quality", "natural resources"]


def midpoint_endpoint_links(version):
    """{midpoint: [endpoints]} of the main (with long-term) ReCiPe endpoint methods."""
    data = load_dataset("overview_main", version)
    categories = data[LABELS[0]]["impact_category"].unique()
    links = {}
    for ic in categories:
        endpoint = ic.split(" - ")[1]
        if endpoint in ENDPOINTS:
            links.setdefault(get_midpoint(ic), set()).add(endpoint)
    return {mp: [ep for ep in ENDPOINTS if ep in eps] for mp, eps in links.items()}


def _order(links):
    """Midpoints sorted by their endpoints (first endpoint, then number of endpoints, then name),
    so that midpoints shared by two endpoints lie between the two groups and few lines cross."""
    def key(mp):
        eps = links[mp]
        first = ENDPOINTS.index(eps[0])
        return (first + 0.5 * (len(eps) - 1), mp)
    return sorted(links, key=key)


FADE_ALPHA = 0.2

# size for a 16:9 PowerPoint slide (13.33 x 7.5 in): fills the height between slide title and footer
# (about 5.8 in), with the aspect ratio of the original layout; save_figure (bbox_inches="tight") adds
# 0.1 in on each side, so the saved image is FIGSIZE + 0.2 in (6.15 x 5.8 in). Fonts in pt (original x 1.1)
FIGSIZE = (5.95, 5.6)
FONT = dict(midpoint=11, endpoint=12, endpoint_split=11, heading=13, legend=10)
LINEWIDTH = 1.4


LT_HATCH = ".."  # long-term part, as in the temporal-scope panels of main figure 2
ST_FRACTION = 0.6  # width share of the short-term part; the name is centred on it, clear of the hatching


def _faded(color, alpha):
    rgba = mcolors.to_rgba(color)
    return rgba[:3] + (rgba[3] * alpha,)


def _box(ax, x, y, w, h, text, facecolor, textcolor="black", fontsize=10, bold=False, alpha=1.0,
         split=False, hatched=False):
    """Rounded box; alpha multiplies the opacity of the face colour (climate change is already translucent).
    split: left part short-term (face colour), right part long-term (lightened, hatched), as in main figure 2.
    hatched: the whole box long-term (lightened, hatched); the text gets a background so it stays readable."""
    text_bbox = None
    if hatched:
        facecolor = lighten_color(facecolor, 0.5)
        text_bbox = dict(boxstyle="round,pad=0.3", facecolor=_faded(facecolor, alpha), edgecolor="none")
    style = "round,pad=0,rounding_size=0.08"
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=style,
                                facecolor=_faded(facecolor, alpha), zorder=2,
                                **(dict(edgecolor=_faded("black", alpha), linewidth=0, hatch=LT_HATCH) if hatched
                                   else dict(edgecolor="none"))))
    if split:
        lt = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=style, zorder=2,
                            facecolor=_faded(lighten_color(facecolor, 0.5), alpha),
                            edgecolor=_faded("black", alpha), linewidth=0, hatch=LT_HATCH)
        ax.add_patch(lt)
        x_split = x - w / 2 + ST_FRACTION * w
        lt.set_clip_path(Rectangle((x_split, y - h / 2), w, h, transform=ax.transData))
        x = (x - w / 2 + x_split) / 2
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, color=textcolor, zorder=3,
            fontweight="bold" if bold else "normal", alpha=alpha, bbox=text_bbox)


def mapping_figure(version, faded=(), split_lt=(), split_endpoints=()):
    """The schematic; midpoints in `faded` (and their links) are drawn faded out; boxes of the midpoints
    in `split_lt` are split into a short-term and a long-term part. Endpoints in `split_endpoints` get two
    stacked boxes ('<endpoint> short-term' above '<endpoint> long-term'): all midpoints link to the
    short-term box, the midpoints in `split_lt` also to the long-term box."""
    links = midpoint_endpoint_links(version)
    midpoints = _order(links)

    n = len(midpoints)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)  # the axes fill the figure: saved size = FIGSIZE
    x_mp, x_ep = 0.0, 3.4
    w_mp, w_ep, h_mp, h_ep = 2.4, 1.4, 0.75, 1.6
    y_mp = {mp: n - 1 - i for i, mp in enumerate(midpoints)}

    # endpoints: centred on their midpoints
    y_ep = {ep: np.mean([y_mp[mp] for mp in midpoints if ep in links[mp]]) for ep in ENDPOINTS}
    # split endpoints: (endpoint, part) -> centre; the two boxes together are taller than an unsplit box
    h_part, gap = h_ep, 0.2
    targets = {}
    for ep in ENDPOINTS:
        if ep in split_endpoints:
            targets[(ep, "short-term")] = y_ep[ep] + (h_part + gap) / 2
            targets[(ep, "long-term")] = y_ep[ep] - (h_part + gap) / 2
        else:
            targets[(ep, None)] = y_ep[ep]

    for mp in midpoints:
        alpha = FADE_ALPHA if mp in faded else 1.0
        _box(ax, x_mp, y_mp[mp], w_mp, h_mp, mp, midpoint2hex[mp], alpha=alpha,
             split=mp in split_lt, fontsize=FONT["midpoint"])
        ends = []
        for ep in links[mp]:
            if ep in split_endpoints:
                ends.append((ep, "short-term"))
                if mp in split_lt:
                    ends.append((ep, "long-term"))
            else:
                ends.append((ep, None))
        for k, end in enumerate(ends):
            # with several links, the lines leave the box slightly above/below its centre
            dy = 0 if len(ends) == 1 else 0.12 - 0.24 * k / (len(ends) - 1)
            ax.annotate("", xy=(x_ep - w_ep / 2, targets[end]), xytext=(x_mp + w_mp / 2, y_mp[mp] + dy),
                        arrowprops=dict(arrowstyle="-", color=endpoint_colors[end[0]], lw=LINEWIDTH, alpha=0.8 * alpha,
                                        shrinkA=0, shrinkB=0), zorder=1)
    for (ep, part), y in targets.items():
        if part is None:
            _box(ax, x_ep, y, w_ep, h_ep, textwrap.fill(ep, 10), endpoint_colors[ep],
                 textcolor="white", fontsize=FONT["endpoint"], bold=True)
        else:
            long = part == "long-term"
            _box(ax, x_ep, y, w_ep, h_part, textwrap.fill(ep, 10) + "\n" + part, endpoint_colors[ep],
                 textcolor="black" if long else "white", fontsize=FONT["endpoint_split"], bold=True,
                 hatched=long)

    ax.text(x_mp, n - 0.2, "Midpoint", ha="center", va="bottom", fontsize=FONT["heading"])
    ax.text(x_ep, n - 0.2, "Endpoint", ha="center", va="bottom", fontsize=FONT["heading"])
    ax.set_xlim(x_mp - w_mp / 2 - 0.05, x_ep + w_ep / 2 + 0.05)
    ax.set_ylim(-0.6, n + 0.3)
    ax.axis("off")
    if split_lt:
        handles = [Patch(facecolor="gray", label="short-term"),
                   Patch(facecolor=lighten_color("gray", 0.5), edgecolor="black", linewidth=0,
                         hatch=LT_HATCH, label="long-term")]
        # in the empty space below the "Endpoint" heading, so the figure keeps the size of the other variants
        ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(x_ep, n - 0.4),
                  bbox_transform=ax.transData, ncol=1, frameon=False, fontsize=FONT["legend"],
                  handlelength=2.5, handleheight=1.2, borderaxespad=0)

    table = pd.DataFrame([(mp, ep) for mp in midpoints for ep in links[mp]], columns=["midpoint", "endpoint"])
    return fig, {"midpoint_endpoint_links": table}


def make(version):
    return mapping_figure(version)


if __name__ == "__main__":
    main(__spec__.name)
