"""Matplotlib visualizations. Every function returns a matplotlib Figure
built from the live Cache object, so nothing is hard-coded."""
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

GREEN, RED, BLUE, GREY = "#16a34a", "#dc2626", "#2563eb", "#9ca3af"
LIGHT = {"invalid": "#e5e7eb", "valid": "#dbeafe",
         "hit": "#bbf7d0", "miss": "#fecaca"}
MAX_ROWS = 64


def _empty(msg):
    fig = Figure(figsize=(6, 1.6))
    ax = fig.subplots()
    ax.axis("off")
    ax.text(0.5, 0.5, msg, ha="center", va="center", fontsize=11, color="#6b7280")
    return fig


# ---------------------------------------------------------------- 1
def plot_cache_structure(cache):
    cfg, last = cache.config, cache.last_result
    n = min(cfg.num_lines, MAX_ROWS)
    gap = 0.25 if (cfg.ways > 1 and cfg.num_sets > 1) else 0.0
    fig = Figure(figsize=(8, max(2.6, 0.42 * n + 1.2)))
    ax = fig.subplots()
    cols = [0.2, 1.4, 2.6, 3.6, 5.2, 7.3]
    for x, h in zip(cols, ["Line", "Set", "Valid", "Tag", "Block", "Last access"]):
        ax.text(x, -0.15, h, fontweight="bold", va="center", fontsize=9)
    y = 0.5
    for ln in cache.lines[:n]:
        if ln.index and ln.index % cfg.ways == 0:
            y += gap
        if last is not None and ln.index == last.line_index:
            color = LIGHT["hit"] if last.hit else LIGHT["miss"]
        else:
            color = LIGHT["valid"] if ln.valid else LIGHT["invalid"]
        ax.add_patch(Rectangle((0, y - 0.4), 9.6, 0.8, fc=color, ec="#6b7280", lw=0.8))
        vals = [str(ln.index), str(ln.set_index), "1" if ln.valid else "0",
                str(ln.tag) if ln.valid else "-",
                str(ln.block) if ln.valid else "-",
                ("#%d (addr %d)" % (ln.last_access, ln.last_address)) if ln.valid else "-"]
        for x, v in zip(cols, vals):
            ax.text(x, y, v, va="center", fontsize=9)
        y += 1
    ax.set_xlim(0, 9.6)
    ax.set_ylim(y, -0.7)
    ax.axis("off")
    title = f"Cache structure - {cfg.mapping_label}"
    if cfg.num_lines > n:
        title += f" (first {n} of {cfg.num_lines} lines)"
    ax.set_title(title, fontsize=11)
    ax.text(9.6, y + 0.1, "green = last access hit, red = last access miss",
            ha="right", fontsize=8, color="#6b7280")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------- 2
def plot_mapping(cache, max_blocks=12):
    cfg = cache.config
    if not cache.history:
        return _empty("Access some addresses to see memory-to-cache mapping")
    seen = []
    for r in reversed(cache.history):          # most recent distinct blocks
        if r.block not in seen:
            seen.append(r.block)
        if len(seen) == max_blocks:
            break
    seen.reverse()
    sets = sorted({b % cfg.num_sets for b in seen}) \
        if cfg.num_sets > 16 else list(range(cfg.num_sets))
    h = max(3.0, 0.55 * max(len(seen), len(sets)) + 1.2)
    fig = Figure(figsize=(8, h))
    ax = fig.subplots()
    ys_b = {b: i for i, b in enumerate(seen)}
    ys_s = {s: i * len(seen) / max(len(sets), 1) + 0.0 for i, s in enumerate(sets)}
    scale = max(len(seen), len(sets))
    ys_b = {b: (i + 0.5) * scale / len(seen) for b, i in ys_b.items()}
    ys_s = {s: (i + 0.5) * scale / len(sets) for i, s in enumerate(sets)}
    last_block = cache.last_result.block
    palette = ["#2563eb", "#9333ea", "#ea580c", "#0d9488", "#be185d",
               "#65a30d", "#ca8a04", "#4b5563"]
    for b in seen:
        s = b % cfg.num_sets
        col = palette[s % len(palette)]
        lw = 3 if b == last_block else 1.2
        ax.plot([2.2, 6.0], [ys_b[b], ys_s[s]], color=col, lw=lw,
                alpha=1.0 if b == last_block else 0.6)
        ax.add_patch(Rectangle((0.2, ys_b[b] - 0.22), 2.0, 0.44, fc="#f3f4f6",
                               ec="#111827", lw=2 if b == last_block else 0.8))
        ax.text(1.2, ys_b[b], f"Block {b}", ha="center", va="center", fontsize=9)
    label = "Line" if cfg.mapping == "direct" else "Set"
    for s in sets:
        base = s * cfg.ways
        res = [str(cache.lines[base + w].block) if cache.lines[base + w].valid
               else "-" for w in range(cfg.ways)]
        txt = f"{label} {s}: [" + ", ".join(res[:8]) + (", ..." if cfg.ways > 8 else "") + "]"
        ax.add_patch(Rectangle((6.0, ys_s[s] - 0.25), 3.9, 0.5, fc="#dbeafe",
                               ec="#1e3a8a", lw=0.8))
        ax.text(7.95, ys_s[s], txt, ha="center", va="center", fontsize=8)
    ax.text(1.2, -0.3, "Main memory blocks", ha="center", fontweight="bold", fontsize=9)
    ax.text(7.95, -0.3, "Cache (resident blocks)", ha="center", fontweight="bold", fontsize=9)
    ax.set_xlim(0, 10)
    ax.set_ylim(scale + 0.2, -0.7)
    ax.axis("off")
    ax.set_title("Memory-to-cache mapping (recent blocks; bold = last access)", fontsize=10)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------- 3
def plot_timeline(cache):
    hist = cache.history
    if not hist:
        return _empty("No accesses yet")
    n = len(hist)
    fig = Figure(figsize=(max(6, min(14, 0.4 * n + 2)), 4.2))
    ax1, ax2 = fig.subplots(2, 1, gridspec_kw={"height_ratios": [1, 1.4]})
    for r in hist:
        ax1.add_patch(Rectangle((r.access_no - 0.45, 0), 0.9, 1,
                                fc=GREEN if r.hit else RED))
        if n <= 40:
            ax1.text(r.access_no, 0.5, "H" if r.hit else "M", ha="center",
                     va="center", color="white", fontweight="bold", fontsize=9)
    ax1.set_xlim(0.4, n + 0.6)
    ax1.set_ylim(0, 1)
    ax1.set_yticks([])
    ax1.set_title("Hit (green) / Miss (red) indicator for every access", fontsize=10)
    hits, cum = 0, []
    for r in hist:
        hits += r.hit
        cum.append(100.0 * hits / r.access_no)
    ax2.plot([r.access_no for r in hist], cum, marker="o", color=BLUE)
    ax2.set_ylim(-5, 105)
    ax2.set_xlim(0.4, n + 0.6)
    ax2.set_xlabel("Access number")
    ax2.set_ylabel("Cumulative hit ratio (%)")
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def plot_ratio_bars(cache):
    s = cache.stats
    fig = Figure(figsize=(4.6, 3.4))
    ax = fig.subplots()
    bars = ax.bar(["Hit ratio", "Miss ratio"], [s.hit_ratio, s.miss_ratio],
                  color=[GREEN, RED])
    for b, v in zip(bars, [s.hit_ratio, s.miss_ratio]):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}%", ha="center")
    ax.set_ylim(0, 115)
    ax.set_ylabel("Percent of accesses")
    ax.set_title(f"Hit / miss ratio ({s.total} accesses)", fontsize=10)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------- 4
def plot_replacement_queue(cache, set_index=0):
    cfg = cache.config
    if cfg.mapping == "direct":
        return _empty("Direct mapping has no replacement policy:\n"
                      "each block can live in exactly one line.")
    ways = cfg.ways
    shown = min(ways, 16)
    order = cache.eviction_order(set_index)
    full = len(order) == ways
    fig = Figure(figsize=(max(6, 1.3 * shown + 1), 2.7))
    ax = fig.subplots()
    for i in range(shown):
        if i < len(order):
            is_victim = (i == 0 and full)
            ax.add_patch(Rectangle((i * 1.2, 0), 1.0, 1, fc="#dbeafe",
                                   ec=RED if is_victim else "#1e3a8a",
                                   lw=3 if is_victim else 1))
            ax.text(i * 1.2 + 0.5, 0.5, f"Block\n{order[i]}", ha="center", va="center")
            if is_victim:
                ax.text(i * 1.2 + 0.5, 1.2, "NEXT\nVICTIM", ha="center",
                        color=RED, fontweight="bold", fontsize=8)
        else:
            ax.add_patch(Rectangle((i * 1.2, 0), 1.0, 1, fc="white", ec=GREY, ls="--"))
            ax.text(i * 1.2 + 0.5, 0.5, "empty", ha="center", va="center", color=GREY)
    if cfg.policy == "FIFO":
        left, right = "oldest inserted", "newest inserted"
        name = "FIFO queue (hits do NOT change the order)"
    else:
        left, right = "least recently used", "most recently used"
        name = "LRU stack (every hit moves a block to the right)"
    ax.text(0.5, -0.35, left, ha="center", fontsize=8)
    ax.text((shown - 1) * 1.2 + 0.5, -0.35, right, ha="center", fontsize=8)
    ax.annotate("", xy=((shown - 1) * 1.2 + 0.5, -0.15), xytext=(0.5, -0.15),
                arrowprops=dict(arrowstyle="->", color="#6b7280"))
    ax.set_xlim(-0.2, shown * 1.2)
    ax.set_ylim(-0.6, 1.8)
    ax.axis("off")
    ax.set_title(f"{name} - set {set_index}", fontsize=10)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------- 5
def plot_comparison(rows):
    if not rows or rows[0]["Total Accesses"] == 0:
        return _empty("No accesses to compare")
    labels = [r["Mapping"] for r in rows]
    fig = Figure(figsize=(10, 3.8))
    a1, a2 = fig.subplots(1, 2)
    w, xs = 0.26, range(len(rows))
    for off, key, col in ((-w, "Hits", GREEN), (0, "Misses", RED),
                          (w, "Replacements", "#f59e0b")):
        bars = a1.bar([x + off for x in xs], [r[key] for r in rows], w,
                      label=key, color=col)
        for b in bars:
            a1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.1,
                    int(b.get_height()), ha="center", fontsize=8)
    a1.set_xticks(list(xs))
    a1.set_xticklabels(labels, fontsize=8)
    a1.set_title("Hits / misses / replacements", fontsize=10)
    a1.legend(fontsize=8)
    bars = a2.bar(labels, [r["Hit Ratio (%)"] for r in rows],
                  color=["#6366f1", "#14b8a6", "#f97316"])
    for b in bars:
        a2.text(b.get_x() + b.get_width() / 2, b.get_height() + 1,
                f"{b.get_height():.1f}%", ha="center", fontsize=9)
    a2.set_ylim(0, 115)
    a2.tick_params(axis="x", labelsize=8)
    a2.set_title("Hit ratio (%)", fontsize=10)
    fig.tight_layout()
    return fig
