"""Generate the end-to-end ML pipeline diagram for the final report.

Recreate:
    python scripts/generate_pipeline_diagram.py
"""

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt


def draw_box(
    ax,
    x,
    y,
    w,
    h,
    title,
    body,
    facecolor="#ffffff",
    edgecolor="#cbd5d8",
    title_color="#16232a",
    body_color="#33434b",
    badge=None,
    badge_bg="#2c6285",
    linewidth=1.3,
):
    box = mpatches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.003,rounding_size=0.014",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
        zorder=3,
    )
    ax.add_patch(box)

    if badge:
        bw = 0.024
        bh = 0.036
        badge_patch = mpatches.FancyBboxPatch(
            (x + 0.011, y + h - bh - 0.014),
            bw,
            bh,
            boxstyle="round,pad=0.002,rounding_size=0.007",
            facecolor=badge_bg,
            edgecolor="none",
            zorder=4,
        )
        ax.add_patch(badge_patch)
        ax.text(
            x + 0.011 + bw / 2,
            y + h - bh / 2 - 0.014,
            badge,
            ha="center",
            va="center",
            fontsize=8.6,
            fontweight="bold",
            color="#ffffff",
            zorder=5,
        )
        title_x = x + 0.011 + bw + 0.011
    else:
        title_x = x + 0.014

    ax.text(
        title_x,
        y + h - 0.032,
        title,
        ha="left",
        va="center",
        fontsize=10.3,
        fontweight="bold",
        color=title_color,
        zorder=5,
    )
    ax.text(
        x + 0.013,
        y + h - 0.068,
        body,
        ha="left",
        va="top",
        fontsize=8.1,
        color=body_color,
        linespacing=1.38,
        zorder=5,
    )


def draw_arrow(ax, x0, y0, x1, y1, color="#2c6285", lw=2.0):
    arrow = mpatches.FancyArrowPatch(
        (x0, y0),
        (x1, y1),
        arrowstyle="-|>",
        mutation_scale=13,
        color=color,
        linewidth=lw,
        zorder=4,
    )
    ax.add_patch(arrow)


def main():
    out = Path(__file__).resolve().parents[1] / "reports" / "final" / "pipeline.png"
    out.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(15.6, 8.3), dpi=220)
    fig.patch.set_facecolor("#f5f3ee")
    ax.set_facecolor("#f5f3ee")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header
    ax.text(
        0.022,
        0.954,
        "End-to-End Causal Early Sepsis Warning Pipeline (PhysioNet/CinC 2019)",
        fontsize=15.5,
        fontweight="bold",
        color="#16232a",
        ha="left",
        va="center",
    )
    ax.text(
        0.022,
        0.918,
        "Shared causal feature contract, stay-level split isolation, freeze-before-test governance, and two-speed monitoring  (AWS v9, run c25799fb)",
        fontsize=9.4,
        color="#4d5d66",
        ha="left",
        va="center",
    )

    # Development & Frozen Zones
    ax.add_patch(
        mpatches.FancyBboxPatch(
            (0.020, 0.252),
            0.652,
            0.630,
            boxstyle="round,pad=0.004,rounding_size=0.014",
            facecolor="#eef3f5",
            edgecolor="#bfd0da",
            linewidth=1.2,
            zorder=1,
        )
    )
    ax.text(
        0.032,
        0.862,
        "DEVELOPMENT & MODEL SELECTION  (Hospital A: Train / Calibration / Validation ONLY)",
        fontsize=8.5,
        fontweight="bold",
        color="#2c6285",
        ha="left",
        va="center",
        zorder=2,
    )

    ax.add_patch(
        mpatches.FancyBboxPatch(
            (0.732, 0.252),
            0.248,
            0.630,
            boxstyle="round,pad=0.004,rounding_size=0.014",
            facecolor="#f7ede7",
            edgecolor="#d9a58b",
            linewidth=1.2,
            zorder=1,
        )
    )
    ax.text(
        0.744,
        0.862,
        "FROZEN EVALUATION & PRODUCTION",
        fontsize=8.5,
        fontweight="bold",
        color="#b84f1e",
        ha="left",
        va="center",
        zorder=2,
    )

    # Vertical freeze boundary between zones (x = 0.702)
    freeze_x = 0.702
    ax.plot([freeze_x, freeze_x], [0.252, 0.884], color="#b84f1e", linestyle="--", linewidth=2.0, zorder=2)
    ax.text(
        freeze_x,
        0.858,
        "MODEL FREEZE\nSHA-256 + MLflow\n@production",
        fontsize=7.3,
        fontweight="bold",
        color="#b84f1e",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.30", "facecolor": "#f5f3ee", "edgecolor": "#b84f1e", "lw": 1.1},
        zorder=6,
    )

    # Box geometry: crisp gutters between boxes
    y_top = 0.596
    y_bot = 0.278
    h_box = 0.236
    w_dev = 0.186
    xs = [0.034, 0.252, 0.470]  # gap = 0.032 between boxes

    draw_box(
        ax,
        xs[0],
        y_top,
        w_dev,
        h_box,
        "Ingest & Validate",
        "40,336 stays / 1.55M rows\n"
        "• PSV -> Parquet (prepare)\n"
        "• SHA-256 manifest + DVC\n"
        "• Pandera schema checks\n"
        "• Extreme-value review log\n"
        "  (flags only, never drops)",
        badge="1",
    )
    draw_box(
        ax,
        xs[1],
        y_top,
        w_dev,
        h_box,
        "Stay-Level Split",
        "Stratified seed = 42\n"
        "• Hosp A (20,336 stays):\n"
        "  55% Train (11,183)\n"
        "  15% Cal (3,051)\n"
        "  15% Val (3,051)\n"
        "  15% Int. Test (3,051)\n"
        "• Hosp B: 20,000 Ext. Test",
        badge="2",
    )
    draw_box(
        ax,
        xs[2],
        y_top,
        w_dev,
        h_box,
        "Causal Features",
        "276 features / hour (6 h)\n"
        "• 34 vitals/labs x 8 stats:\n"
        "  last (ffill), missing_now,\n"
        "  never_seen, hrs_since,\n"
        "  6 h mean, std, change, cnt\n"
        "• 4 static/time (Age, ICULOS...)\n"
        "• Unit1 / Unit2 excluded",
        badge="3",
    )

    draw_box(
        ax,
        xs[0],
        y_bot,
        w_dev,
        h_box,
        "Tune & Train",
        "Pure-NumPy model suite\n"
        "• LR, Random Forest, GBDT\n"
        "  + Constant Prior & SIRS\n"
        "• 3-fold stay-grouped CV (AP)\n"
        "• Train median impute (LR);\n"
        "  missing-value bin (trees)\n"
        "• MLflow tracking + lineage",
        badge="4",
    )
    draw_box(
        ax,
        xs[1],
        y_bot,
        w_dev,
        h_box,
        "Platt Calibration",
        "Frozen estimator on Cal split\n"
        "• 3,051 Hospital A stays\n"
        "• Sigmoid calibration fit\n"
        "  without refitting base models\n"
        "• Selected RF Brier score:\n"
        "  0.1332 -> 0.0201\n"
        "  (prior baseline: 0.0213)",
        badge="5",
    )
    draw_box(
        ax,
        xs[2],
        y_bot,
        w_dev,
        h_box,
        "Policy & 1-SE Select",
        "Validation split (3,051 stays)\n"
        "• Budget <= 0.20 FA / non-\n"
        "  septic patient-day\n"
        "• 6 h per-stay cooldown\n"
        "• 1-SE rule (200 stay draws)\n"
        "  -> numpy_random_forest\n"
        "  (thr 0.05, util 0.381)",
        badge="6",
    )

    x_prod = 0.746
    w_prod = 0.220
    draw_box(
        ax,
        x_prod,
        y_top,
        w_prod,
        h_box,
        "Single Frozen Test",
        "Scored ONCE after promotion\n"
        "• MLflow gates + human signoff\n"
        "• Internal Test (A, 3,051):\n"
        "  Util 0.351 | FA/d 0.145\n"
        "  Early Recall 53.9%\n"
        "• External Test (B, 20,000):\n"
        "  Util 0.174 | FA/d 0.084",
        facecolor="#ffffff",
        edgecolor="#d9a58b",
        badge="7",
        badge_bg="#b84f1e",
    )
    draw_box(
        ax,
        x_prod,
        y_bot,
        w_prod,
        h_box,
        "Serve & Monitor",
        "FastAPI + Docker / AWS ECS\n"
        "• SHA-256 verified bundle load\n"
        "• Shared build_features() code\n"
        "• Demo p50 41 ms (24 h, 2 vCPU)\n"
        "• Two-speed drift monitor:\n"
        "  Fast: schema, missing, PSI\n"
        "  Slow: settled-label utility/cal",
        facecolor="#0f2a33",
        edgecolor="#0f2a33",
        title_color="#f5f3ee",
        body_color="#d5e1e6",
        badge="8",
        badge_bg="#b84f1e",
    )

    # Row 1 arrows
    draw_arrow(ax, xs[0] + w_dev + 0.005, y_top + h_box / 2, xs[1] - 0.005, y_top + h_box / 2)
    draw_arrow(ax, xs[1] + w_dev + 0.005, y_top + h_box / 2, xs[2] - 0.005, y_top + h_box / 2)

    # Row 1 -> Row 2 routed connector in the middle gutter
    mid_y = (y_top + y_bot + h_box) / 2
    ax.plot([xs[2] + w_dev / 2, xs[2] + w_dev / 2], [y_top - 0.005, mid_y], color="#2c6285", lw=2.0, zorder=4)
    ax.plot([xs[2] + w_dev / 2, xs[0] + w_dev / 2], [mid_y, mid_y], color="#2c6285", lw=2.0, zorder=4)
    draw_arrow(ax, xs[0] + w_dev / 2, mid_y, xs[0] + w_dev / 2, y_bot + h_box + 0.005, color="#2c6285", lw=2.0)

    # Row 2 arrows
    draw_arrow(ax, xs[0] + w_dev + 0.005, y_bot + h_box / 2, xs[1] - 0.005, y_bot + h_box / 2)
    draw_arrow(ax, xs[1] + w_dev + 0.005, y_bot + h_box / 2, xs[2] - 0.005, y_bot + h_box / 2)

    # Clean orthogonal elbow crossing the freeze boundary from Box 6 -> Box 7 and Box 8
    branch_x = freeze_x
    y6_mid = y_bot + h_box / 2
    y7_mid = y_top + h_box / 2
    ax.plot([xs[2] + w_dev + 0.005, branch_x], [y6_mid, y6_mid], color="#b84f1e", lw=2.2, zorder=4)
    ax.plot([branch_x, branch_x], [y6_mid, y7_mid], color="#b84f1e", lw=2.2, zorder=4)
    draw_arrow(ax, branch_x, y7_mid, x_prod - 0.005, y7_mid, color="#b84f1e", lw=2.2)
    draw_arrow(ax, branch_x, y6_mid, x_prod - 0.005, y6_mid, color="#b84f1e", lw=2.2)

    # Box 7 -> Box 8 vertical arrow
    draw_arrow(ax, x_prod + w_prod / 2, y_top - 0.005, x_prod + w_prod / 2, y_bot + h_box + 0.005, color="#b84f1e", lw=1.8)

    # Bottom callouts
    clean_cards = [
        (
            0.020,
            0.305,
            "#eaf1f6",
            "#9ab8cb",
            "#1c4763",
            "Zero Future Leakage (Invariant-Tested)",
            "Forward-fill and 6 h trailing windows stay strictly\n"
            "within each stay. Unit tests corrupt hour t+1 and\n"
            "verify features and predictions <= t stay identical.",
        ),
        (
            0.345,
            0.310,
            "#eaf1f6",
            "#9ab8cb",
            "#1c4763",
            "Zero Training / Serving Feature Skew",
            "Training, offline replay, and FastAPI (/score,\n"
            "/predict) execute the same build_features() module,\n"
            "enforcing the saved 276-column SHA-256 contract.",
        ),
        (
            0.675,
            0.305,
            "#fbe9df",
            "#d9a58b",
            "#8c3810",
            "Governance & Clinical Safety Boundary",
            "Research benchmark only (not a clinical diagnosis).\n"
            "No automatic retraining from drift alerts; Hospital B\n"
            "is never used to retune models or thresholds.",
        ),
    ]
    for cx, cw, bg, ec, tc, ctitle, cbody in clean_cards:
        ax.add_patch(
            mpatches.FancyBboxPatch(
                (cx, 0.055),
                cw,
                0.165,
                boxstyle="round,pad=0.004,rounding_size=0.012",
                facecolor=bg,
                edgecolor=ec,
                linewidth=1.1,
                zorder=3,
            )
        )
        ax.text(cx + 0.012, 0.194, ctitle, fontsize=9.1, fontweight="bold", color=tc, ha="left", va="center", zorder=4)
        ax.text(
            cx + 0.012,
            0.164,
            cbody,
            fontsize=8.1,
            color="#2b3a42",
            ha="left",
            va="top",
            linespacing=1.42,
            zorder=4,
        )

    ax.text(
        0.022,
        0.018,
        "Recreate: python scripts/generate_pipeline_diagram.py",
        fontsize=7.6,
        color="#6a7982",
        family="monospace",
        ha="left",
        va="center",
    )

    plt.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    fig.savefig(out, dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
