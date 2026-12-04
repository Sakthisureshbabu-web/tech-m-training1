import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def cost_breakdown(result, currency, path):
    lines = result["cost_lines"]
    labels, values = list(lines)[::-1], list(lines.values())[::-1]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.barh(labels, values, color="#2F6EBA")
    for k, v in enumerate(values):
        ax.text(v, k, f"  {v:,.0f}", va="center", fontsize=8)
    ax.set_title(f"Yearly Copilot cost by component ({currency}) – total {result['total_cost']:,.0f}")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M"))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, max(values) * 1.25 if max(values) else 1)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def sensitivity_heatmap(hours_rows, active_cols, grid, path):
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.imshow(grid, cmap="RdYlGn", vmin=-1, vmax=3, aspect="auto")
    ax.set_xticks(range(len(active_cols)), [f"{a:.0%} active" for a in active_cols])
    ax.set_yticks(range(len(hours_rows)), [f"{h:.1f} h/week" for h in hours_rows])
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            ax.text(c, r, f"{v:.0%}", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.set_title("ROI sensitivity: hours saved × adoption")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
