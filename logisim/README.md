# Logisim-Only Cache Memory Mapping Simulator

File: [cache_simulator.circ](file:///c:/Users/paree/Downloads/cache-simulator-full-project/logisim/cache_simulator.circ) (Logisim 2.7.1 XML format — compatible with **Logisim 2.7.1** and **Logisim-evolution**).

This circuit runs the complete cache simulation **entirely inside Logisim**, with no external Python or web runtime required.

## Cache Geometry
- **Cache size:** 64 bytes
- **Block size:** 16 bytes (`Block_Num = A[7:4]`, `Block_Offset = A[3:0]`)
- **Number of lines:** 4 lines (`Line 0`–`Line 3`)
- **Address width:** 8 bits (`0x00`–`0xFF` / `0`–`255`)

## Circuits Included
1. **`main`** — Interactive & ROM-driven Comparison Dashboard:
   - Drives all five cache architectures in parallel from a shared active address, clock, and reset.
   - Displays live `Active_Addr` (`Addr HI` / `Addr LO` Hex Digit Displays), `Block_Num`, `Block_Offset`, `Step`, and `Seq_Done` LED.
   - **Built-in Demo Sequence ROM (`Manual_Mode = 0`, default)** with 4 preset traces selected via `Seq_Sel[1:0]`:
     - `00` (**FIFO vs LRU Demo**, 8 accesses, default): `0, 16, 32, 48, 0, 64, 0, 16` (`00, 10, 20, 30, 00, 40, 00, 10`)
     - `01` (**Conflict Demo**, 4 accesses): `0, 64, 0, 64` (`00, 40, 00, 40`)
     - `10` (**Comparison Demo**, 12 accesses): `0, 16, 32, 48, 0, 64, 0, 16, 80, 5, 21, 64` (`00, 10, 20, 30, 00, 40, 00, 10, 50, 05, 15, 40`)
     - `11` (**Set-Assoc Probe**, 8 accesses): `87, 0, 32, 64, 87, 5, 21, 37` (`57, 00, 20, 40, 57, 05, 15, 25`)
   - **Live Cache Line Contents Inspector** (`View_Arch[2:0]`): inspects `Line 0`–`Line 3` (`Valid` LED + `Block #` Hex Digit Display and pin) for any selected architecture (`0=Direct`, `1=FA-FIFO`, `2=FA-LRU`, `3=2Way-FIFO`, `4=2Way-LRU`).
2. **`Direct_Mapping`** — 4 lines, 1-way (`Index = A[5:4]`, `Tag = A[7:6]`), valid/tag registers, comparators, hit/miss/replacement logic, and 8-bit `HitCnt` / `MissCnt` / `ReplCnt`.
3. **`Fully_Assoc_FIFO`** — 4 lines, parallel tag comparison (`Tag = A[7:4]`), empty-line-first priority, and 2-bit `FifoPtr` (`0 -> 1 -> 2 -> 3 -> 0`) advancing on misses.
4. **`Fully_Assoc_LRU`** — 4 lines, parallel tag comparison (`Tag = A[7:4]`), empty-line-first priority, and a synchronous **4×4 hardware LRU reference matrix** (`M_ij`).
5. **`Set_Assoc_2Way_FIFO`** — 2 sets × 2 ways (`Set = A[4]`, `Tag = A[7:5]`), empty-way-first priority, and per-set 1-bit FIFO toggle (`Fifo0`, `Fifo1`).
6. **`Set_Assoc_2Way_LRU`** — 2 sets × 2 ways (`Set = A[4]`, `Tag = A[7:5]`), empty-way-first priority, and per-set 1-bit LRU tracker (`LRU0`, `LRU1`).

## How to Simulate in Logisim
### Option A: Auto-Run Built-in Demo Sequences (Default)
1. Open [cache_simulator.circ](file:///c:/Users/paree/Downloads/cache-simulator-full-project/logisim/cache_simulator.circ) in Logisim (`Simulate` → `Simulation Enabled` checked).
2. Keep `Manual_Mode` = `0` (default) and optionally pick `Seq_Sel` (`00`–`11`) and `View_Arch` (`0`–`4`).
3. Press **Ctrl+K** (`Simulate` → `Ticks Enabled`) to auto-step through the sequence (or **Ctrl+T** twice per step). It stops automatically when `Seq_Done` lights up!
4. Click **Reset** (using the Poke Tool) to clear all caches, counters, and `Step` back to `0`.

### Option B: Manual Address Stepping
1. Set `Manual_Mode` = `1` and click **Reset** once.
2. Enter an 8-bit address on `Address_In[7:0]` (e.g., `0100 0000` for `64` / `0x40`).
3. Toggle `Access_Clk` (`Ctrl+T` twice per memory access) to clock the access and inspect `HIT` / `MISS` / `Replaced`, counters, and cache lines.

## Expected Results for Built-in Sequences
| Sequence (`Seq_Sel`) | Direct Mapping | Fully Assoc (FIFO) | Fully Assoc (LRU) | 2-Way Set (FIFO) | 2-Way Set (LRU) |
|---|---|---|---|---|---|
| `00`: `0, 16, 32, 48, 0, 64, 0, 16` | `2 / 6 / 2` | `1 / 7 / 3` | `2 / 6 / 2` | `2 / 6 / 2` | `3 / 5 / 1` |
| `01`: `0, 64, 0, 64` | `0 / 4 / 3` | `2 / 2 / 0` | `2 / 2 / 0` | `2 / 2 / 0` | `2 / 2 / 0` |
| `10`: `0, 16, 32, 48, 0, 64, 0, 16, 80, 5, 21, 64` | `3 / 9 / 5` | `4 / 8 / 4` | `5 / 7 / 3` | `4 / 8 / 4` | `6 / 6 / 2` |
| `11`: `87, 0, 32, 64, 87, 5, 21, 37` | `2 / 6 / 3` | `3 / 5 / 1` | `2 / 6 / 2` | `1 / 7 / 3` | `1 / 7 / 3` |

*(Counts shown as `HitCnt / MissCnt / ReplCnt`.)*
