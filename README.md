# CO SIMULATION — Simulation of Cache Memory Mapping Techniques

**Built by:** Pareekshith  
**Topic:** CO SIMULATION  
**Course:** Computer Organization (1BCSCO304), VVCE  

Interactive simulator for **Direct**, **Fully Associative** and
**Set-Associative** cache mapping with **FIFO** and **LRU** replacement.

- **Online Web Simulator (GitHub Pages):** https://pareekshith-raj-sy.github.io/Cache-Simulation/
- **Local Python / Streamlit App:** `run_app.bat` (opens at http://localhost:8501)
- **Logisim Hardware Circuit:** [logisim/cache_simulator.circ](logisim/cache_simulator.circ) (see [logisim/README.md](logisim/README.md))

## Folder structure
```
cache_simulator/
├── app.py                  Streamlit dashboard (UI only)
├── generate_figures.py     Draws sample plots from real simulations -> figures/
├── requirements.txt
├── setup.bat / run_app.bat / run_tests.bat   (Windows helpers)
├── cache_sim/              Simulation logic (no UI code)
│   ├── address.py          decimal / hex address parsing
│   ├── cache.py            CacheConfig, Cache, mapping + hit/miss logic
│   ├── replacement.py      FIFO, LRU (deque based), NoPolicy for direct
│   ├── stats.py            hits, misses, ratios, replacements
│   ├── compare.py          same sequence on all three mappings
│   ├── samples.py          sample access sequences
│   └── viz.py              matplotlib figures
├── tests/test_cache.py     TC01-TC10 + 9 extra tests (19 total)
├── report/                 REPORT_DRAFT.md, test_results.txt
└── figures/                generated plots (NOT UI screenshots)
```

## Install and run (Windows 10/11, VS Code)
1. Install Python 3.10+ (tick "Add Python to PATH"). Open the folder in VS Code (File > Open Folder).
2. Open the VS Code terminal (Ctrl+`) and run:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
   (or just double-click `setup.bat`)
3. Run the tests:
```
python -m unittest discover -s tests -v
```
4. Start the dashboard (opens at http://localhost:8501):
```
streamlit run app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process Bypass` first, or use `cmd`.

## Using the dashboard
1. Sidebar: set cache size, block size, mapping, policy (and ways for set-associative) -> **Apply configuration**.
2. Type one address and press **Access Memory**, or pick a sample / type many addresses and press **Load**.
3. **Next Step** runs one pending address; **Run Simulation** runs all (slider = delay, 0 = instant); **Pause** stops; **Reset Cache** clears cache + stats + history; **Clear History** clears only the history table.
4. Tabs: Cache Contents, Statistics, Access History (CSV download), Visualizations, Compare Mappings, Help.
Addresses: plain numbers use the chosen base; `0x1F` and `1Fh` are always hex.

## Sample inputs with expected outputs (64 B cache, 16 B blocks = 4 lines)
| Sequence (decimal) | Mapping | Expected |
|---|---|---|
| 0, 64, 0, 64 | Direct | 0 hits, 4 misses, 3 replacements (blocks 0 and 4 both use line 0) |
| 0, 64, 0, 64 | Fully assoc. | 2 hits, 2 misses, 0 replacements |
| 0,16,32,48,0,64,0,16 | Fully, FIFO | hits at access 5 only -> 1 hit, 7 misses |
| 0,16,32,48,0,64,0,16 | Fully, LRU | hits at accesses 5 and 7 -> 2 hits, 6 misses |
| 87 | 2-way set (2 sets) | block 5, offset 7, set 1, tag 2 |

## Real screenshots for the report (you must capture these)
Screenshots cannot be produced by a script, so run the app and capture them yourself
(Windows: **Win + Shift + S**, paste/save as PNG). Suggested settings: cache 64 B, block 16 B.

| Figure | How to get it |
|---|---|
| 1 Main interface | Fresh app, before any access |
| 2 Direct mapping | Mapping = Direct, Apply, load "Conflict demo", Run; show Cache Contents tab |
| 3 Fully associative | Mapping = Fully Associative, Apply, load "Locality demo", Run |
| 4 Set-associative | Mapping = Set-Associative, 2 ways, Apply, load "Locality demo", Run |
| 5 FIFO demo | Fully, FIFO, Apply, sample "FIFO vs LRU demo", Run; Visualizations tab (queue) |
| 6 LRU demo | Same with LRU |
| 7 Hit/miss statistics | Statistics tab after a run |
| 8 Access history | Access History tab |
| 9 Final comparison | Compare Mappings tab |

`python generate_figures.py` also writes plots to `figures/`; these are drawn by the simulator's
plotting code and are **not** screenshots - label them as "generated plots" if you use them.
