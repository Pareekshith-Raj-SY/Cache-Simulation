"""Generate sample figures (PNG) from REAL simulation runs.

NOTE: these are plots drawn by the simulator's own plotting code, NOT
screenshots of the Streamlit window. Take real screenshots of the running
app for the report (see README.md).
"""
import os
from cache_sim import Cache, CacheConfig, compare_mappings
from cache_sim import viz

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=130)
    print("saved", name)


seq = [0, 16, 32, 48, 0, 64, 0, 16, 80, 5, 21, 64]
for mapping, ways in (("direct", 1), ("fully", 4), ("set", 2)):
    c = Cache(CacheConfig(64, 16, mapping, ways, "LRU"))
    c.run(seq)
    save(viz.plot_cache_structure(c), f"gen_structure_{mapping}.png")
    save(viz.plot_mapping(c), f"gen_mapping_{mapping}.png")

# FIFO vs LRU on the same fully associative cache
fill = [0, 16, 32, 48, 0, 64]
for pol in ("FIFO", "LRU"):
    c = Cache(CacheConfig(64, 16, "fully", policy=pol))
    c.run(fill)
    save(viz.plot_replacement_queue(c, 0), f"gen_queue_{pol.lower()}.png")
    save(viz.plot_timeline(c), f"gen_timeline_{pol.lower()}.png")
    save(viz.plot_ratio_bars(c), f"gen_ratio_{pol.lower()}.png")

rows = compare_mappings(seq, 64, 16, ways=2, policy="LRU")
save(viz.plot_comparison(rows), "gen_comparison.png")
for r in rows:
    print(r)
