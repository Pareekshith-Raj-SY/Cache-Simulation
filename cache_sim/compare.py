"""Run the same address sequence on all three mapping techniques."""
from .cache import Cache, CacheConfig


def compare_mappings(addresses, cache_size, block_size, ways=2, policy="LRU"):
    """Same capacity, same block size, same sequence for every mapping."""
    setups = [
        ("Direct Mapping", CacheConfig(cache_size, block_size, "direct")),
        ("Fully Associative",
         CacheConfig(cache_size, block_size, "fully", policy=policy)),
        (f"{ways}-Way Set Associative",
         CacheConfig(cache_size, block_size, "set", ways, policy)),
    ]
    rows = []
    for label, cfg in setups:
        cache = Cache(cfg)
        cache.run(addresses)
        s = cache.stats
        rows.append({
            "Mapping": label,
            "Total Accesses": s.total,
            "Hits": s.hits,
            "Misses": s.misses,
            "Hit Ratio (%)": round(s.hit_ratio, 2),
            "Miss Ratio (%)": round(s.miss_ratio, 2),
            "Replacements": s.replacements,
        })
    return rows


def explain_comparison(rows):
    """Plain-English observations generated from the measured numbers."""
    if not rows or rows[0]["Total Accesses"] == 0:
        return ["No accesses to compare yet."]
    notes = []
    best = max(r["Hit Ratio (%)"] for r in rows)
    winners = [r["Mapping"] for r in rows if r["Hit Ratio (%)"] == best]
    if len(winners) == len(rows):
        notes.append(f"All three mappings gave the same hit ratio ({best}%) "
                     "for this sequence.")
    else:
        notes.append(f"Highest hit ratio ({best}%): {', '.join(winners)}.")
    d, f, s = rows
    if d["Misses"] > f["Misses"]:
        notes.append(f"Direct mapping had {d['Misses'] - f['Misses']} more "
                     "misses than fully associative mapping: blocks that map "
                     "to the same line keep evicting each other (conflict "
                     "misses).")
    elif d["Misses"] == f["Misses"]:
        notes.append("Direct mapping suffered no extra conflict misses here.")
    if s["Misses"] < d["Misses"]:
        notes.append("Set-associative mapping removed some direct-mapping "
                     "conflicts by allowing several lines per set.")
    notes.append("Fully associative mapping can only miss because a block is "
                 "new or because the whole cache is full (no conflict "
                 "misses), but needs the most comparators in hardware.")
    return notes
