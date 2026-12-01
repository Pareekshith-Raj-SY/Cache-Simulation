"""Cache Memory Mapping Simulator - Streamlit dashboard.

Run with:  streamlit run app.py
All numbers shown here come from cache_sim.Cache (no hard-coded results).
"""
import time

import pandas as pd
import streamlit as st

from cache_sim import (Cache, CacheConfig, compare_mappings,
                       explain_comparison, generate_samples,
                       parse_address, parse_address_list)
from cache_sim import viz

MAPPING_OPTIONS = {
    "Direct Mapping": "direct",
    "Fully Associative Mapping": "fully",
    "Set-Associative Mapping": "set",
}

st.set_page_config(page_title="Cache Memory Mapping Simulator",
                   page_icon="🧠", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem;}
div[data-testid="stMetric"] {background:#f8fafc; border:1px solid #e2e8f0;
    border-radius:10px; padding:10px 14px;}
</style>
""", unsafe_allow_html=True)

ss = st.session_state


# ------------------------------------------------------------------ state
def init_state():
    if "cache" in ss:
        return
    ss.in_cache_size = 128
    ss.in_block_size = 16
    ss.in_mapping = "Set-Associative Mapping"
    ss.in_policy = "LRU"
    ss.in_base = "Decimal"
    ss.seq_text = ""
    ss.single_addr = ""
    ss.delay = 0.5
    ss.cache = Cache(CacheConfig(128, 16, "set", 2, "LRU"))
    ss.loaded = []        # the sequence last loaded by the user
    ss.pending = []       # addresses still to be simulated
    ss.running = False
    ss.msg = ("info", "Enter an address or load a sample sequence to begin.")


def set_msg(kind, text):
    ss.msg = (kind, text)


def base():
    return 16 if ss.in_base == "Hexadecimal" else 10


def do_access(address):
    r = ss.cache.access(address)
    return r


# -------------------------------------------------------------- callbacks
def cb_apply():
    try:
        cfg = CacheConfig(int(ss.in_cache_size), int(ss.in_block_size),
                          MAPPING_OPTIONS[ss.in_mapping],
                          int(ss.get("in_ways", 2)), ss.in_policy)
    except ValueError as e:
        set_msg("error", f"Invalid configuration: {e}")
        return
    ss.cache = Cache(cfg)
    ss.pending = list(ss.loaded)
    ss.running = False
    set_msg("success", f"Configuration applied: {cfg.mapping_label}, "
                       f"{cfg.num_lines} lines, {cfg.num_sets} set(s). "
                       "Cache was reset.")


def cb_access():
    try:
        addr = parse_address(ss.single_addr, base())
    except ValueError as e:
        set_msg("error", str(e))
        return
    r = do_access(addr)
    set_msg("success" if r.hit else "warning",
            f"Access #{r.access_no}: address {r.address} (block {r.block}) -> "
            f"{r.event}")


def cb_load_sequence():
    try:
        seq = parse_address_list(ss.seq_text, base())
    except ValueError as e:
        set_msg("error", str(e))
        return
    ss.loaded = list(seq)
    ss.pending = list(seq)
    ss.running = False
    set_msg("info", f"Loaded {len(seq)} addresses. Use Next Step or Run Simulation.")


def cb_load_sample():
    samples = generate_samples(ss.cache.config)
    seq = samples[ss.sample_choice]
    fmt = (lambda a: "0x%X" % a) if base() == 16 else str
    ss.seq_text = " ".join(fmt(a) for a in seq)
    ss.loaded = list(seq)
    ss.pending = list(seq)
    ss.running = False
    set_msg("info", f"Sample loaded ({len(seq)} addresses). Use Next Step or Run Simulation.")


def cb_next():
    if not ss.pending:
        set_msg("warning", "No pending addresses. Load a sequence first.")
        return
    r = do_access(ss.pending.pop(0))
    set_msg("success" if r.hit else "warning",
            f"Access #{r.access_no}: address {r.address} (block {r.block}) -> "
            f"{r.event}")


def cb_run():
    if not ss.pending:
        set_msg("warning", "No pending addresses. Load a sequence first.")
        return
    if ss.delay <= 0:
        n = len(ss.pending)
        while ss.pending:
            do_access(ss.pending.pop(0))
        set_msg("success", f"Simulation finished ({n} accesses).")
    else:
        ss.running = True
        set_msg("info", "Simulation running... press Pause to stop.")


def cb_pause():
    ss.running = False
    set_msg("info", f"Simulation paused. {len(ss.pending)} address(es) remaining.")


def cb_reset():
    ss.cache.reset()
    ss.pending = list(ss.loaded)
    ss.running = False
    set_msg("info", "Cache, statistics and history reset. "
                    "The loaded sequence is ready to run again.")


def cb_clear_history():
    ss.cache.clear_history()
    set_msg("info", "Access history cleared (cache contents and statistics are unchanged).")


init_state()

# one simulation step per script run while 'Run Simulation' is active
if ss.running:
    if ss.pending:
        do_access(ss.pending.pop(0))
    if not ss.pending:
        ss.running = False
        set_msg("success", "Simulation finished.")

cache = ss.cache
cfg = cache.config

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    st.number_input("Total cache size (bytes)", min_value=1, max_value=65536,
                    step=16, key="in_cache_size")
    st.number_input("Block size (bytes)", min_value=1, max_value=4096,
                    step=1, key="in_block_size")
    st.selectbox("Mapping technique", list(MAPPING_OPTIONS), key="in_mapping")
    st.selectbox("Replacement policy", ["FIFO", "LRU"], key="in_policy",
                 disabled=MAPPING_OPTIONS[ss.in_mapping] == "direct")
    if MAPPING_OPTIONS[ss.in_mapping] == "direct":
        st.caption("Direct mapping has one fixed line per block, "
                   "so no replacement policy is used.")

    geom_ok = (ss.in_cache_size > 0 and ss.in_block_size > 0
               and ss.in_cache_size % ss.in_block_size == 0)
    if geom_ok:
        lines = ss.in_cache_size // ss.in_block_size
        divisors = [d for d in range(1, lines + 1) if lines % d == 0]
        m = MAPPING_OPTIONS[ss.in_mapping]
        if m == "set":
            if ss.get("in_ways") not in divisors:
                ss.in_ways = 2 if 2 in divisors else divisors[0]
            st.selectbox("Associativity (ways per set)", divisors, key="in_ways")
            ways = ss.in_ways
        else:
            ways = 1 if m == "direct" else lines
        st.info(f"**Cache lines:** {lines}  \n**Associativity:** {ways}-way  \n"
                f"**Number of sets:** {lines // ways}")
    else:
        st.error("Cache size must be a multiple of the block size.")

    st.button("Apply configuration (resets cache)", on_click=cb_apply,
              type="primary")
    st.divider()
    st.caption(f"Active: **{cfg.mapping_label}**, {cfg.cache_size} B cache, "
               f"{cfg.block_size} B blocks, {cfg.num_lines} lines, "
               f"{cfg.num_sets} set(s), policy {cfg.policy_label}.")

# ------------------------------------------------------------------ header
st.title("🧠 Cache Memory Mapping Simulator")
st.caption("Direct · Fully Associative · Set-Associative mapping with FIFO and LRU replacement")

kind, text = ss.msg
getattr(st, kind)(text)

# ------------------------------------------------------- address input panel
left, right = st.columns([1, 2])
with left:
    st.subheader("Memory address input")
    st.radio("Number base for plain numbers", ["Decimal", "Hexadecimal"],
             key="in_base", horizontal=True)
    st.text_input("Single address (e.g. 37, 0x25 or 25h)", key="single_addr")
    st.button("▶ Access Memory", on_click=cb_access, type="primary")
with right:
    st.subheader("Multiple addresses / sample sequences")
    st.text_area("Address sequence (separate by space, comma or new line)",
                 key="seq_text", height=90)
    c1, c2 = st.columns([3, 1])
    with c1:
        st.selectbox("Sample sequences", list(generate_samples(cfg)),
                     key="sample_choice")
    with c2:
        st.write("")
        st.write("")
        st.button("Load sample", on_click=cb_load_sample)
    st.button("Load typed sequence", on_click=cb_load_sequence)

# ------------------------------------------------------- simulation controls
st.subheader("Simulation controls")
b1, b2, b3, b4, b5, b6 = st.columns(6)
b1.button("⏭ Next Step", on_click=cb_next)
b2.button("🏃 Run Simulation", on_click=cb_run)
b3.button("⏸ Pause Simulation", on_click=cb_pause)
b4.button("🔄 Reset Cache", on_click=cb_reset)
b5.button("🧹 Clear History", on_click=cb_clear_history)
b6.slider("Step delay (s)", 0.0, 2.0, step=0.1, key="delay",
          help="0 = run everything instantly")
if ss.pending:
    nxt = ", ".join(str(a) for a in ss.pending[:10])
    st.caption(f"Pending addresses: **{len(ss.pending)}** — next: {nxt}"
               + (" ..." if len(ss.pending) > 10 else ""))

# ----------------------------------------------------- last access breakdown
if cache.last_result:
    r = cache.last_result
    st.markdown("##### Last access breakdown")
    set_name = "Cache line (= set)" if cfg.mapping == "direct" else "Set number"
    info = {
        "Access #": r.access_no,
        "Address (dec)": r.address,
        "Address (hex)": "0x%X" % r.address,
        "Address (bin)": format(r.address, "b"),
        "Block number": r.block,
        "Block offset": r.offset,
        set_name: r.set_index,
        "Tag": r.tag,
        "Line used": r.line_index,
        "Result": "HIT ✅" if r.hit else "MISS ❌",
        "Replaced block": "-" if r.replaced_block is None else r.replaced_block,
    }
    st.dataframe(pd.DataFrame([{k: str(v) for k, v in info.items()}]),
                 hide_index=True)

# ------------------------------------------------------------------- tabs
tab_cache, tab_stats, tab_hist, tab_viz, tab_cmp, tab_help = st.tabs([
    "📦 Cache Contents", "📊 Statistics", "🧾 Access History",
    "🎨 Visualizations", "⚖️ Compare Mappings", "📘 Help"])

with tab_cache:
    df = pd.DataFrame(cache.snapshot_rows())

    def highlight(row):
        lr = cache.last_result
        if lr is not None and row["Line"] == lr.line_index:
            c = "background-color: #bbf7d0" if lr.hit else "background-color: #fecaca"
            return [c] * len(row)
        return [""] * len(row)

    st.dataframe(df.style.apply(highlight, axis=1), hide_index=True)
    st.caption("Green row = line used by the last access (hit). "
               "Red row = line loaded by the last access (miss).")

with tab_stats:
    s = cache.stats
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Total accesses", s.total)
    m2.metric("Cache hits", s.hits)
    m3.metric("Cache misses", s.misses)
    m4.metric("Hit ratio", f"{s.hit_ratio:.2f} %")
    m5.metric("Miss ratio", f"{s.miss_ratio:.2f} %")
    m6.metric("Replacements", s.replacements)
    cl, cr = st.columns(2)
    cl.pyplot(viz.plot_ratio_bars(cache))
    cr.pyplot(viz.plot_timeline(cache))

with tab_hist:
    rows = cache.history_rows()
    if rows:
        hdf = pd.DataFrame(rows)

        def color_result(v):
            return ("background-color:#bbf7d0" if v == "HIT"
                    else "background-color:#fecaca" if v == "MISS" else "")

        st.dataframe(hdf.style.map(color_result, subset=["Result"]),
                     hide_index=True)
        st.download_button("Download history as CSV",
                           hdf.to_csv(index=False).encode("utf-8"),
                           file_name="access_history.csv", mime="text/csv")
    else:
        st.info("No accesses recorded yet.")

with tab_viz:
    st.markdown("#### Cache memory structure")
    st.pyplot(viz.plot_cache_structure(cache))
    st.markdown("#### Memory-to-cache mapping")
    st.pyplot(viz.plot_mapping(cache))
    st.markdown("#### Hit / miss indicators and cumulative hit ratio")
    st.pyplot(viz.plot_timeline(cache))
    st.markdown(f"#### Replacement visualization ({cfg.policy_label})")
    default_set = cache.last_result.set_index if cache.last_result else 0
    if cfg.mapping != "direct":
        chosen = st.selectbox("Set to inspect", list(range(cfg.num_sets)),
                              index=default_set if default_set < cfg.num_sets else 0,
                              key="queue_set")
    else:
        chosen = 0
    st.pyplot(viz.plot_replacement_queue(cache, chosen))

with tab_cmp:
    st.markdown("Same address sequence, same total capacity "
                f"({cfg.cache_size} B, {cfg.block_size} B blocks, {cfg.num_lines} lines) "
                "on all three mapping techniques.")
    seq = ss.loaded if ss.loaded else [r.address for r in cache.history]
    st.caption(f"Sequence used: {'loaded sequence' if ss.loaded else 'addresses accessed so far'} "
               f"({len(seq)} accesses)")
    divisors = [d for d in range(1, cfg.num_lines + 1) if cfg.num_lines % d == 0]
    if ss.get("cmp_ways") not in divisors:
        ss.cmp_ways = 2 if 2 in divisors else divisors[0]
    k1, k2 = st.columns(2)
    k1.selectbox("Ways for set-associative cache", divisors, key="cmp_ways")
    k2.radio("Replacement policy (associative caches)", ["FIFO", "LRU"],
             key="cmp_policy", horizontal=True)
    if seq:
        crow = compare_mappings(seq, cfg.cache_size, cfg.block_size,
                                ss.cmp_ways, ss.cmp_policy)
        st.dataframe(pd.DataFrame(crow), hide_index=True)
        st.pyplot(viz.plot_comparison(crow))
        st.markdown("**Observations (generated from the numbers above):**")
        for note in explain_comparison(crow):
            st.write("• " + note)
    else:
        st.info("Load a sequence or access some addresses first.")

with tab_help:
    st.markdown("""
**Formulas used**

* Block number = address // block size  
* Block offset = address % block size  
* Direct: line = block % number of lines, tag = block // number of lines  
* Set-associative: set = block % number of sets, tag = block // number of sets  
* Fully associative: one set; every line is searched; tag = block number  

**Replacement** (only when the chosen set has no empty line)

* FIFO removes the block that was *inserted* first; hits do not change the order.  
* LRU removes the block that was *used* longest ago; every hit refreshes a block.

**Address input**: plain numbers use the selected base; `0x1F` and `1Fh` are always hexadecimal.

**Buttons**: *Access Memory* simulates the single address; *Next Step* simulates the next pending
address; *Run Simulation* simulates all pending ones (with the chosen delay); *Pause* stops a
running simulation; *Reset Cache* clears cache, statistics and history; *Clear History* clears
only the history table.
""")

# keep the animation going while 'Run Simulation' is active
if ss.running:
    time.sleep(ss.delay)
    st.rerun()
