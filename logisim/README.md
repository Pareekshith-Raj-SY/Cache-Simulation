# Logisim Cache Memory Mapping Simulator

File: `cache_simulator.circ` (Logisim 2.7.1 XML format — compatible with both **Logisim 2.7.1** and **Logisim-evolution**).

## Cache Geometry
- **Cache size:** 64 bytes
- **Block size:** 16 bytes (4-bit block offset `A[3:0]`)
- **Number of lines:** 4 lines
- **Address width:** 8 bits (`A[7:0]`, addresses `0x00`–`0xFF` / `0`–`255`)

## Circuits Included
1. **`main`**: Side-by-side comparison dashboard driving all three cache architectures simultaneously from one shared `Address[7:0]`, `Access_Clk`, and `Reset`, plus live `Block_Num` (`A[7:4]`) and `Block_Offset` (`A[3:0]`) readout. Double-click any chip block to inspect its internal logic.
2. **`Direct_Mapping`**: 4-line direct-mapped cache (`Index = A[5:4]`, `Tag = A[7:6]`), valid registers, tag comparators, hit/miss/replacement logic, and 8-bit `HitCnt` / `MissCnt` / `ReplCnt` counters.
3. **`Fully_Assoc_FIFO`**: 4-line fully associative cache (`Tag = A[7:4]`) with parallel tag comparison across all 4 lines and a 2-bit FIFO victim pointer (`0 -> 1 -> 2 -> 3 -> 0`) that advances only on misses.
4. **`Set_Assoc_2Way_LRU`**: 2-set × 2-way set-associative cache (`Set = A[4]`, `Tag = A[7:5]`) with a hardware 1-bit LRU victim tracker per set (`LRU0`, `LRU1`).

## How to Simulate in Logisim
1. Open `logisim/cache_simulator.circ` in Logisim (Simulate → **Simulation Enabled** checked).
2. Select the **Poke Tool** (hand icon).
3. Click **Reset** once to clear all registers and counters to `0`.
4. Set `Address[7:0]` (e.g., `0000 0000` for `0`, `0100 0000` for `64`, `0101 0111` for `87`).
5. Toggle `Access_Clk` (`0 -> 1`, then `1 -> 0` — or press **Ctrl+T** twice per memory access) so the rising clock edge records the access and updates `HIT` / `MISS` / `Replaced` and the counters.

## Expected Results for Sample Sequences
| Sequence (Decimal / Hex) | Direct Mapping | Fully Assoc (FIFO) | 2-Way Set Assoc (LRU) |
|---|---|---|---|
| `0, 64, 0, 64` (`00, 40, 00, 40`) | `HitCnt=0, MissCnt=4, ReplCnt=3` | `HitCnt=2, MissCnt=2, ReplCnt=0` | `HitCnt=2, MissCnt=2, ReplCnt=0` |
| `0, 16, 32, 48, 0, 64, 0, 16` (`00, 10, 20, 30, 00, 40, 00, 10`) | `HitCnt=0, MissCnt=8, ReplCnt=4` | `HitCnt=1, MissCnt=7, ReplCnt=3` | `HitCnt=0, MissCnt=8, ReplCnt=4` |
| `87` (`0x57` = `0101 0111`) | `Block=5, Offset=7, Line=1, Tag=1` | `Block=5, Offset=7, Tag=5` | `Block=5, Offset=7, Set=1, Tag=2` |
