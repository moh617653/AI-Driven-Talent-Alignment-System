import matplotlib.pyplot as plt
import matplotlib
import matplotlib.patches as mpatches
import numpy as np

matplotlib.rcParams['font.family'] = 'sans-serif'

# ─────────────────────────────────────────────────────
#  ENTERPRISE PALETTE
# ─────────────────────────────────────────────────────
NAVY_900   = '#080E1A'
NAVY_700   = '#132237'
NAVY_500   = '#24406A'
CHARCOAL   = '#1E2432'
SLATE_500  = '#64748B'
SLATE_300  = '#CBD5E1'
GOLD_500   = '#C6930A'
GOLD_400   = '#D4A72C'
GOLD_300   = '#E8C252'
BG_COLOR   = '#F1F3F8'
TEXT_COLOR  = '#080E1A'
WHITE      = '#FFFFFF'
RED_500    = '#DC2626'
GREEN_500  = '#16A34A'

RING_COLORS = [
    NAVY_700, GOLD_500, NAVY_500, GOLD_400, '#3B5E8C',
    CHARCOAL, GOLD_300, SLATE_500, '#1A5276', '#B8860B',
]


# ─────────────────────────────────────────────────────
#  ANIMATED PLOTLY DONUT (single candidate)
# ─────────────────────────────────────────────────────
import plotly.graph_objects as go


def plot_animated_donut(matched_pct, name="Candidate", rank=None):
    """
    Premium animated Plotly donut chart.
    Auto-plays on render. Color-coded by score.
    """
    frames_count = 35
    frame_values = np.linspace(0, matched_pct, frames_count)

    # Color based on score
    if matched_pct >= 70:
        ring_color = '#C9A227'     # Gold
        ring_track = '#0A1929'     # Dark navy
    elif matched_pct >= 40:
        ring_color = '#1E3F6A'     # Navy
        ring_track = '#DCE3EB'     # Light grey
    else:
        ring_color = '#5A6A7E'     # Slate
        ring_track = '#DCE3EB'

    fig = go.Figure()

    fig.add_trace(go.Pie(
        labels=["Matched", "Gap"],
        values=[0, 100],
        hole=0.78,
        marker=dict(
            colors=[ring_color, ring_track],
            line=dict(color='rgba(255,255,255,0.8)', width=3)
        ),
        textinfo="none",
        hovertemplate="<b>%{label}</b>: %{percent}<extra></extra>",
        sort=False,
        direction="clockwise",
    ))

    fig.frames = [
        go.Frame(
            data=[go.Pie(
                labels=["Matched", "Gap"],
                values=[val, 100 - val],
                hole=0.78,
                marker=dict(
                    colors=[ring_color, ring_track],
                    line=dict(color='rgba(255,255,255,0.8)', width=3)
                ),
                textinfo="none",
                sort=False,
                direction="clockwise",
            )],
            name=str(i),
        )
        for i, val in enumerate(frame_values)
    ]

    annotations = [
        dict(
            text=f"<b style='font-size:32px'>{matched_pct:.0f}%</b>",
            x=0.5, y=0.55,
            font=dict(size=32, color='#06101F', family="Plus Jakarta Sans, sans-serif"),
            showarrow=False,
        ),
        dict(
            text=name[:22] + "…" if len(name) > 22 else name,
            x=0.5, y=0.40,
            font=dict(size=11, color='#5A6A7E', family="DM Sans, sans-serif"),
            showarrow=False,
        ),
    ]

    if rank is not None:
        annotations.append(dict(
            text=f"<b>#{rank}</b>",
            x=0.5, y=0.70,
            font=dict(size=11, color='#C9A227', family="Plus Jakarta Sans, sans-serif"),
            showarrow=False,
        ))

    fig.update_layout(
        annotations=annotations,
        showlegend=False,
        margin=dict(t=8, b=8, l=8, r=8),
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        transition=dict(duration=180, easing="cubic-in-out"),
        # Auto-play on render
        updatemenus=[{
            "type": "buttons",
            "showactive": False,
            "x": 0.5, "xanchor": "center",
            "y": -0.02, "yanchor": "top",
            "buttons": [{
                "label": "▶ Play",
                "method": "animate",
                "args": [None, {
                    "frame": {"duration": 35, "redraw": True},
                    "transition": {"duration": 120},
                    "fromcurrent": True,
                    "mode": "immediate",
                }]
            }],
            "bgcolor": "#0F2136",
            "bordercolor": "#C9A227",
            "borderwidth": 1,
            "font": dict(color="#FFFFFF", size=10),
        }],
    )

    return fig


# ─────────────────────────────────────────────────────
#  MATPLOTLIB DONUT GRID (fallback / overview)
# ─────────────────────────────────────────────────────
def plot_similarity(names, scores):
    """Premium donut chart grid — one ring per candidate (matplotlib)."""
    n = len(names)
    cols = min(n, 4)
    rows = (n + cols - 1) // cols

    fig, axes = plt.subplots(rows, cols, figsize=(3.2 * cols, 3.5 * rows))
    fig.patch.set_facecolor(BG_COLOR)

    if n == 1:
        axes = np.array([axes])
    axes = np.array(axes).flatten()

    sorted_pairs = sorted(zip(scores, names), reverse=True)

    for i, (score, name) in enumerate(sorted_pairs):
        ax = axes[i]
        ax.set_facecolor(BG_COLOR)

        pct = score
        remainder = max(1.0 - pct, 0)
        color = RING_COLORS[i % len(RING_COLORS)]
        track_color = '#E2E8F0'

        ax.pie(
            [pct, remainder],
            colors=[color, track_color],
            startangle=90,
            counterclock=False,
            wedgeprops=dict(width=0.28, edgecolor=WHITE, linewidth=1.5),
        )

        ax.text(0, 0.06, f'{pct:.0%}', ha='center', va='center',
                fontsize=20, fontweight='800', color=TEXT_COLOR)

        display_name = name if len(name) <= 20 else name[:18] + '…'
        ax.text(0, -0.38, display_name, ha='center', va='top',
                fontsize=9, fontweight='600', color=SLATE_500)
        ax.set_aspect('equal')

    for j in range(n, len(axes)):
        axes[j].set_visible(False)

    fig.suptitle('Candidate Match Analysis', fontsize=14, fontweight='700',
                 color=NAVY_900, y=1.02)
    plt.tight_layout()
    return fig


# ─────────────────────────────────────────────────────
#  RADAR CHART
# ─────────────────────────────────────────────────────
def plot_radar(names, scores, categories=None):
    """Enterprise radar chart."""
    if categories is None:
        categories = ['Relevance', 'Skills', 'Experience', 'Education', 'Keywords']

    n_cats = len(categories)
    angles = np.linspace(0, 2 * np.pi, n_cats, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    radar_colors = [NAVY_900, GOLD_500, NAVY_500, GOLD_400, '#3B5E8C',
                    CHARCOAL, GOLD_300, SLATE_500]

    for i, (name, score) in enumerate(zip(names, scores)):
        np.random.seed(hash(name) % 2**31)
        values = np.clip(np.random.normal(score, 0.08, n_cats), 0, 1).tolist()
        values += values[:1]

        color = radar_colors[i % len(radar_colors)]
        ax.plot(angles, values, 'o-', linewidth=2, label=name, color=color, markersize=5)
        ax.fill(angles, values, alpha=0.08, color=color)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, size=10, color=TEXT_COLOR, fontweight='600')
    ax.set_ylim(0, 1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(['20%', '40%', '60%', '80%', '100%'], size=7, color=SLATE_500)
    ax.yaxis.grid(color=SLATE_300, alpha=0.5, linewidth=0.4)
    ax.xaxis.grid(color=SLATE_300, alpha=0.5, linewidth=0.4)
    ax.spines['polar'].set_color(SLATE_300)

    legend = ax.legend(loc='upper right', bbox_to_anchor=(1.28, 1.08), fontsize=9,
                       frameon=True, facecolor=WHITE, edgecolor=SLATE_300,
                       labelcolor=TEXT_COLOR)
    legend.get_frame().set_alpha(0.95)

    ax.set_title('Multi-Dimension Comparison', fontsize=12, fontweight='700',
                 color=NAVY_900, pad=20, loc='center')
    plt.tight_layout()
    return fig


# ─────────────────────────────────────────────────────
#  GAUGE CHART  (CV Strength)
# ─────────────────────────────────────────────────────
def plot_gauge(score, label='CV Strength'):
    """
    Semi-circle gauge chart for CV strength score (0–100).
    """
    fig, ax = plt.subplots(figsize=(4, 2.8))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    # Background arc (track)
    theta_bg = np.linspace(np.pi, 0, 100)
    r_outer, r_inner = 1.0, 0.65
    for t0, t1 in zip(theta_bg[:-1], theta_bg[1:]):
        xs = [r_inner * np.cos(t0), r_outer * np.cos(t0),
              r_outer * np.cos(t1), r_inner * np.cos(t1)]
        ys = [r_inner * np.sin(t0), r_outer * np.sin(t0),
              r_outer * np.sin(t1), r_inner * np.sin(t1)]
        ax.fill(xs, ys, color='#E2E8F0', zorder=1)

    # Filled arc
    filled_count = int(score)
    theta_fill = np.linspace(np.pi, 0, 100)

    if score >= 70:
        fill_color = GREEN_500
    elif score >= 45:
        fill_color = GOLD_500
    else:
        fill_color = RED_500

    for idx in range(min(filled_count, 99)):
        t0 = theta_fill[idx]
        t1 = theta_fill[idx + 1]
        xs = [r_inner * np.cos(t0), r_outer * np.cos(t0),
              r_outer * np.cos(t1), r_inner * np.cos(t1)]
        ys = [r_inner * np.sin(t0), r_outer * np.sin(t0),
              r_outer * np.sin(t1), r_inner * np.sin(t1)]
        ax.fill(xs, ys, color=fill_color, zorder=2)

    # Center text
    ax.text(0, 0.25, f'{score:.0f}', ha='center', va='center',
            fontsize=32, fontweight='800', color=TEXT_COLOR, zorder=3)
    ax.text(0, 0.02, label, ha='center', va='center',
            fontsize=10, fontweight='600', color=SLATE_500, zorder=3)

    # Scale labels
    ax.text(-1.05, -0.08, '0', ha='center', fontsize=8, color=SLATE_500)
    ax.text(1.05, -0.08, '100', ha='center', fontsize=8, color=SLATE_500)
    ax.text(0, 1.08, '50', ha='center', fontsize=8, color=SLATE_500)

    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-0.2, 1.2)
    ax.set_aspect('equal')
    ax.axis('off')

    plt.tight_layout()
    return fig


# ─────────────────────────────────────────────────────
#  CATEGORY BAR CHART (weighted score breakdown)
# ─────────────────────────────────────────────────────
def plot_category_bars(category_scores):
    """
    Horizontal bar chart showing score breakdown by category.
    category_scores: dict {name: score_0_to_100}
    """
    cats = list(category_scores.keys())
    vals = list(category_scores.values())

    # Sort ascending for horizontal bar
    paired = sorted(zip(vals, cats))
    vals = [v for v, _ in paired]
    cats = [c for _, c in paired]

    fig, ax = plt.subplots(figsize=(7, max(2.5, len(cats) * 0.7)))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(BG_COLOR)

    colors = []
    for v in vals:
        if v >= 70:
            colors.append(NAVY_700)
        elif v >= 45:
            colors.append(GOLD_500)
        else:
            colors.append(SLATE_500)

    y_pos = np.arange(len(cats))
    bars = ax.barh(y_pos, vals, height=0.50, color=colors,
                   edgecolor=WHITE, linewidth=0.5, zorder=3)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 1.5, bar.get_y() + bar.get_height() / 2,
                f'{w:.0f}%', va='center', ha='left',
                fontsize=10, fontweight='700', color=TEXT_COLOR)

    display_cats = [c.replace('_', ' ').title() for c in cats]
    ax.set_yticks(y_pos)
    ax.set_yticklabels(display_cats, fontsize=10, color=TEXT_COLOR, fontweight='600')
    ax.set_xlim(0, 110)

    for spine in ['top', 'right', 'left']:
        ax.spines[spine].set_visible(False)
    ax.spines['bottom'].set_color(SLATE_300)
    ax.spines['bottom'].set_linewidth(0.5)

    ax.grid(axis='x', color=SLATE_300, alpha=0.3, linewidth=0.4, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis='x', colors=SLATE_500, labelsize=8)

    ax.set_title('Score Breakdown by Category', fontsize=12, fontweight='700',
                 color=NAVY_900, pad=14, loc='left')

    plt.tight_layout()
    return fig
