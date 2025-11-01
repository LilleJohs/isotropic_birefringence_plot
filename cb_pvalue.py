import matplotlib.pyplot as plt
import numpy as np
import datetime
import matplotlib.dates as mdates
from scipy.stats import norm
from matplotlib.patches import Wedge
from matplotlib.figure import Figure
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from io import BytesIO
from matplotlib import rcParams
from matplotlib.lines import Line2D


# ==== Example data ====
data = [
    {"sigma": 1.1, "beta_mean": 0.31, "beta_std": 0.284, "pos": "over", "experiment": ["Planck HFI", "Planck LFI"],  "date": "2016-12-01", "citation": "Planck XLIX 2016", "foreground_model": False},
    {"sigma": 2.0, "beta_mean": 0.12, "beta_std": 0.06, "pos": "left", "experiment": ["ACT"],  "date": "2020-01-28", "citation": "Namikawa et al. 2020", "foreground_model": False},
    {"sigma": 0.8, "beta_mean": 0.07, "beta_std": 0.09, "pos": "left", "experiment": ["ACT"],  "date": "2020-07-14", "citation": "Choi et al. 2020", "foreground_model": False},
    {"sigma": 2.4, "beta_mean": 0.35, "beta_std": 0.14, "pos": "under", "experiment": ["Planck HFI"],  "date": "2020-11-04", "citation": "M&K 2020", "foreground_model": True},
    {"sigma": 2.7, "beta_mean": 0.3, "beta_std": 0.11, "pos": "under", "experiment": ["Planck HFI"],  "date": "2021-12-15", "citation": "DP, E et al. 2022", "foreground_model": True},
    {"sigma": 3.3, "beta_mean": 0.33, "beta_std": 0.1, "pos": "left", "experiment": ["Planck HFI", "Planck LFI"],  "date": "2022-03-15", "citation": "Eskilt 2022", "foreground_model": True},
    {"sigma": 3.6, "beta_mean": 0.342, "beta_std": 0.094, "pos": "over", "experiment": ["Planck HFI", "Planck LFI", "WMAP"],  "date": "2022-09-07", "citation": "E&K 2022", "foreground_model": True},
    {"sigma": 1.9, "beta_mean": 0.53, "beta_std": 0.28, "pos": "under", "experiment": ["Planck LFI", "WMAP"],  "date": "2023-05-03", "citation": "Eskilt et al. 2023", "foreground_model": True},
    {"sigma": 2.5, "beta_mean": 0.2, "beta_std": 0.08, "pos": "left", "experiment": ["ACT"],     "date": "2025-03-18", "citation": "Louis et al. 2025", "foreground_model": False},
    {"sigma": 2.9, "beta_mean": 0.215, "beta_std": 0.074, "pos": "left", "experiment": ["ACT"],     "date": "2025-08-20", "citation": "DP&K 2025", "foreground_model": False},
    {"sigma": 4.6, "beta_mean": 0.264, "beta_std": 0.058, "pos": "left", "experiment": ["Planck HFI", "Planck LFI", "WMAP", "ACT"], "date": "2025-10-30", "citation": "DP&K 2025 + E&K 2022\n(assuming independent)", "foreground_model": True},
]

# ==== Fonts and general styling ====
rcParams.update({
    "font.size": 14,
    "axes.labelsize": 16,
    "xtick.labelsize": 13,
    "ytick.labelsize": 13,
})

# ==== Colors ====
base_colors = {
    "Planck HFI": "#d62728",
    "Planck LFI": "#ff7f0e",
    "WMAP": "#2ca02c",
    "ACT": "#1f77b4"
}

start_date, end_date = datetime.datetime(2016,8,1), datetime.datetime(2026,6,1)

def make_pie_image_complex(exp_list, size=40, thick_border=False, highlight_combo=False):
    """Return an RGBA image of a small pie for the given experiment list."""
    n = len(exp_list)
    fig = Figure(figsize=(size / 100, size / 100), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    # Expand limits to avoid cropping the thick edge or ring
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.axis("off")
    
    angle = 360 / n
    for i, exp in enumerate(exp_list):
        theta1 = i * angle
        theta2 = (i + 1) * angle
        wedge = Wedge(
            (0, 0), 1, theta1, theta2,
            facecolor=base_colors.get(exp, "gray"),
            edgecolor="black",
            linewidth=0.3
        )
        ax.add_patch(wedge)
        
    if thick_border:
        for i, exp in enumerate(exp_list):
            theta1 = i * angle
            theta2 = (i + 1) * angle
            if highlight_combo and exp == "ACT":
                # Skip ACT border in combo highlight case
                continue
            elif highlight_combo and exp == "Planck HFI":
                theta1 = i * angle + 7  # Extend to cover ACT
            elif highlight_combo and exp == "WMAP":
                theta2 = (i + 1) * angle - 7  # Extend to cover ACT
            border = Wedge(
                (0, 0), 1.05, theta1, theta2,
                width=0.1,
                edgecolor="black",
                facecolor="none",
                linewidth=7
            )
            ax.add_patch(border)

    # Render to RGBA
    buf = BytesIO()
    fig.savefig(buf, format="png", transparent=True, dpi=300)
    plt.close(fig)
    buf.seek(0)
    return plt.imread(buf)


for d in data:
    d["date"] = datetime.datetime.strptime(d["date"], "%Y-%m-%d")
    d["mpl_date"] = mdates.date2num(d["date"])
    d["pval_percent"] = 100 * (1 - norm.cdf(abs(d["sigma"])))

# ==== Plot ====
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True, gridspec_kw={'height_ratios':[2,3]})

# ==== Top plot: beta_mean ====
for d in data:
    # Mark if this entry has a foreground model
    has_foreground_model = d["foreground_model"]
    special_case = (d["citation"] == "DP&K 2025 + E&K 2022\n(assuming independent)")
    
    img = make_pie_image_complex(d["experiment"], size=100,
                         thick_border=has_foreground_model,
                         highlight_combo=special_case)
    imagebox = OffsetImage(img, zoom=0.05)
    ab = AnnotationBbox(imagebox, (d["mpl_date"], d["beta_mean"]),
                        frameon=False, pad=0, box_alignment=(0.5, 0.5))
    ax1.add_artist(ab)
    # Error bars
    ax1.errorbar(d["mpl_date"], d["beta_mean"], yerr=d["beta_std"], fmt='none', ecolor='black', capsize=3)

ax1.set_ylabel("β [deg]", fontsize=14)
ax1.set_xlabel("Date", fontsize=14)
ax1.set_ylim(0.0, 0.65)  # dummy range
# Set specific ticks
yticks = [0, 0.3, 0.6]  # your desired positions
ax1.set_yticks(yticks)

# Set labels with degrees symbol
ylabels = [f"{tick:g}°" for tick in yticks]  # if you want them in degrees
ax1.set_yticklabels(ylabels)
# Hide ticks on the right side
ax1.yaxis.set_tick_params(left=True, right=True, labelright=False)
ax1.axhline(0, color='gray', linestyle='--', linewidth=1)






# ==== Add mini pie charts ====
for d in data:
    # Mark if this entry has a foreground model
    has_foreground_model = d["foreground_model"]
    special_case = (d["citation"] == "DP&K 2025 + E&K 2022\n(assuming independent)")
    
    img = make_pie_image_complex(d["experiment"], size=100,
                         thick_border=has_foreground_model,
                         highlight_combo=special_case)
    
    imagebox = OffsetImage(img, zoom=0.1)
    ab = AnnotationBbox(imagebox, (d["mpl_date"], d["sigma"]),
                        frameon=False, pad=0, box_alignment=(0.5, 0.5))
    ax2.add_artist(ab)

# X-axis
ax2.xaxis_date()
ax2.set_xlim(start_date, end_date)
fig.autofmt_xdate()

# Left Y-axis (sigma, linear)
ax2.set_ylabel("Sigma (σ)", fontsize=14)
ax2.set_ylim(0.45, 5.35)  # min=1
ax2.set_yticks([1,2,3,4,5])


# Desired p-value ticks (percent)
p_ticks_percent = np.array([10, 1, 0.1, 0.01, 0.001, 0.0001])
# Convert percent to fraction
p_ticks_frac = p_ticks_percent / 100
# Compute sigma for each p-value (not used for plotting)
sigma_for_ticks = norm.ppf(1 - p_ticks_frac)
ax2_sec = ax2.twinx()
ax2_sec.set_ylim(ax2.get_ylim())
ax2_sec.set_yticks(sigma_for_ticks)
ax2_sec.set_yticklabels([f"{y:g}%" for y in p_ticks_percent], fontsize=12)
ax2_sec.set_ylabel("P-value", fontsize=14)

# Annotations
for d in data:
    if d["pos"] == "under":
        y_offset = -20
        va = 'top'
        x_offset = 0
        ha = 'center'
    elif d["pos"] == "over":
        y_offset = 20
        va = 'bottom'
        x_offset = 0
        if d["sigma"] < 1.5:
            x_offset = -10
            ha = 'left'
        elseha = 'center'
    elif d["pos"] == "left":
        if d["citation"] == "DP&K 2025":
            y_offset = 10
        else:
            y_offset = 0
        va = 'center'
        x_offset = -17
        ha = 'right'
    ax2.annotate(d["citation"],
                 (d["mpl_date"], d["sigma"]),
                 xytext=(x_offset, y_offset),
                 textcoords="offset points",
                 fontsize=11,
                 color='black',
                 ha=ha,
                 va=va)

# --- Legend for experiments ---
exp_handles = [
    Line2D([0], [0], marker='o', color='none', markerfacecolor=color,
           markeredgecolor='black', markersize=12, label=exp)
    for exp, color in base_colors.items()
]
exp_legend = ax2.legend(
    handles=exp_handles,
    title="Experiment",
    fontsize=12, title_fontsize=13,
    frameon=True,
    loc='upper left'
)


from matplotlib.legend_handler import HandlerPatch
from matplotlib.patches import Circle
class HandlerCircleOutline(HandlerPatch):
    def create_artists(self, legend, orig_handle,
                       xdescent, ydescent, width, height, fontsize, trans):
        # Move the circle slightly down
        x_center = width / 2
        y_center = height / 2 - height * 0.33  # shift down 20% of box height
        radius = min(width, height) * 0.5
        p = Circle(
            (x_center, y_center),
            radius=radius,
            facecolor='none',
            edgecolor='black',
            lw=4
        )
        p.set_transform(trans)
        return [p]

foreground_handle = Circle((0, 0), radius=1.0)

ax2.add_artist(exp_legend)
ax2.legend(
    handles=[foreground_handle],
    labels=["Foreground model"],
    handler_map={foreground_handle: HandlerCircleOutline()},
    fontsize=12, frameon=True,
    loc='upper center',
    bbox_to_anchor=(0.35, 0.988),
    handlelength=2.5,
    handleheight=2.5,
    borderaxespad=0.3
)

plt.suptitle("Isotropic Cosmic Birefringence", fontsize=24, y=0.96)
plt.tight_layout()
plt.subplots_adjust(hspace=0)  # Remove vertical space between subplots


plt.savefig("birefringence_sigma.pdf", dpi=300)
