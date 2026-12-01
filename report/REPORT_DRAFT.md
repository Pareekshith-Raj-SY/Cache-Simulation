# REPORT DRAFT - Simulation of Cache Memory Mapping Techniques

> Fill the <ANGLE BRACKETS>. Chapters 1-3 are ready text. In Chapter 4 the test table is
> from a real run (see test_results.txt); screenshots you must capture yourself (README.md).
> I did not have the reference report file, so the layout follows the chapter list in your
> prompt; adjust numbering/caption style to match your reference report.

## COVER PAGE
Vidyavardhaka College of Engineering, Mysuru
Department of Computer Science and Engineering
Activity Based Assessment
**Project Title: Simulation of Cache Memory Mapping Techniques**
Course: Computer Organization | Course Code: 1BCSCO304
Students: <NAME 1> (<USN>), <NAME 2> (<USN>) ...
Faculty guide: <NAME, DESIGNATION>
CO / PO / PSO / SDG mapping: <as given by your faculty>
Academic year: <YEAR>

## ABSTRACT
Cache memory reduces the speed gap between the processor and main memory. Its performance
depends on how memory blocks are mapped to cache lines and which block is replaced when the
cache is full. This project implements an interactive cache simulator in Python with a
Streamlit dashboard. It supports direct, fully associative and set-associative mapping with
FIFO and LRU replacement, accepts decimal and hexadecimal addresses, and displays cache
contents, hit/miss statistics, access history and visualizations after every access. A
comparison module runs one address sequence on all three mappings at equal capacity. The
simulation logic was verified with 19 automated unit tests checked against hand-calculated
results, all of which passed.

## CHAPTER 1: INTRODUCTION
**1.1 Cache memory.** A small, fast memory between CPU and main memory that holds copies of
recently used blocks, exploiting temporal and spatial locality.
**1.2 Importance.** Average access time = hit time + miss ratio x miss penalty; a high hit ratio
makes the system behave as if all memory were fast.
**1.3 Organization.** The cache has lines; each line has a valid bit, a tag and a data block.
An address is split into block number and block offset: block = address / block size,
offset = address mod block size.
**1.4 Direct mapping.** Line = block mod lines; tag = block / lines. One possible line per block,
so no replacement policy is needed, but blocks that share a line evict each other (conflict misses).
**1.5 Associative mapping.** A block may go in any line; all tags are searched. Fewest conflict
misses, most hardware (a comparator per line).
**1.6 Set-associative mapping.** Set = block mod sets; tag = block / sets. A block may use any
of the k lines of its set (k-way). A compromise between the two above.
**1.7 Hits and misses.** Hit: block found in a valid line with matching tag. Miss: not found; the
block is loaded into an empty line if one exists, otherwise a victim is replaced.
**1.8 FIFO and LRU.** FIFO evicts the block inserted earliest (hits do not matter). LRU evicts the
block unused for the longest time (every hit refreshes it).
**1.9 Objectives.** (1) simulate the three mappings, (2) implement FIFO and LRU, (3) show hits,
misses and contents dynamically, (4) compare mappings at equal capacity, (5) validate by testing.

## CHAPTER 2: SPECIFIC REQUIREMENTS
**Hardware:** PC with Windows 10/11, >= 4 GB RAM, any dual-core processor, 500 MB free disk.
**Software:** Python 3.10+, Visual Studio Code, Streamlit, pandas, matplotlib, web browser.
**Functional:** configure cache size/block size/mapping/policy/associativity; enter decimal or hex
addresses singly or as sequences; Access, Next Step, Run, Pause, Reset, Clear History; show cache
table, statistics, history and visualizations; compare mappings.
**Non-functional:** correctness, responsiveness (update after each access), modularity
(logic separated from UI), usability, portability, testability.
**Tools:** Python 3 (data structures: lists, dataclasses, deque), Streamlit (UI), matplotlib
(charts), unittest (testing), VS Code (IDE).

## CHAPTER 3: SYSTEM DESIGN AND IMPLEMENTATION
**3.1 Architecture.** Three layers: *UI* (app.py) -> *simulation* (cache_sim/cache.py,
replacement.py, stats.py, compare.py, samples.py, address.py) -> *visualization* (viz.py).
The UI never computes results; it only displays values returned by the Cache object.
**3.2 Workflow.** Configure -> enter/load addresses -> parse -> Cache.access() -> update lines,
policy state, statistics, history -> refresh tables and charts.
**3.3 Modules.**
| Module | Role |
|---|---|
| address.py | parses decimal, 0x.. and ..h hexadecimal addresses, with error messages |
| cache.py | CacheConfig (validation, derived lines/sets), CacheLine, Cache.access() |
| replacement.py | FIFOPolicy, LRUPolicy (one deque of ways per set), NoPolicy |
| stats.py | counters for accesses, hits, misses, replacements and ratios |
| compare.py | runs one sequence on direct / fully / k-way caches |
| viz.py | cache structure, mapping, hit-miss timeline, FIFO/LRU queue, comparison charts |
| app.py | Streamlit dashboard and buttons |
**3.4 Address calculation.** block = addr // B; offset = addr % B; set = block % S; tag = block // S,
where S = lines (direct), 1 (fully associative) or lines/k (k-way).
Example (B=16, 2 sets): address 87 -> block 5, offset 7, set 1, tag 2.
**3.5 Mapping algorithm (unified).** Direct = 1-way, fully associative = one set of `lines` ways,
set-associative = k ways. Search the lines of the selected set for a valid line with the tag.
**3.6 Replacement.** Each set has a deque ordered from next victim (left) to newest (right).
FIFO: append on insertion only. LRU: append on insertion and move to the right on every hit.
A victim is chosen only when no empty line exists in the set.
**3.7 State management.** Each line stores valid, tag, block, load time, last-access number and
address. Reset clears lines, policy queues, statistics and history; Clear History clears only
the log.
**3.8 Statistics.** hit ratio = hits/total x 100; miss ratio = misses/total x 100.
Replacements are counted when a valid block is overwritten (including direct-mapped conflicts).
**3.9 Pseudocode.**
```
access(addr):
  block = addr div B ; set = block mod S ; tag = block div S
  for each line in set: if line.valid and line.tag == tag: HIT
  if HIT:  policy.on_hit(set, line) ; record hit
  else:
     if set has an empty line: use it (no replacement)
     else: victim = policy.victim(set) ; replace it
     load block, set valid=1, tag ; policy.on_insert(set, line) ; record miss
```
**3.10 Implementation steps.** (1) address parser, (2) configuration + validation, (3) mapping and
hit/miss logic, (4) replacement policies, (5) statistics, (6) unit tests, (7) comparison module,
(8) visualizations, (9) Streamlit dashboard.

## CHAPTER 4: TESTING AND RESULTS
**4.1 Methodology.** Automated unit tests (Python unittest) compare simulator output with
results calculated by hand for a 64-byte cache with 16-byte blocks (4 lines). Command:
`python -m unittest discover -s tests -v`. Full log: report/test_results.txt.

**4.2 Test cases (all 19 tests passed in the run recorded in test_results.txt)**
| ID | Description | Expected (hand-calculated) | Actual |
|---|---|---|---|
| TC01 | First access | Miss | Pass |
| TC02 | Repeat access to same block | Hit | Pass |
| TC03 | Different blocks 0,16,32 (direct) | Lines 0,1,2 hold blocks 0,1,2; line 3 invalid | Pass |
| TC04 | Direct conflict: addresses 0 then 64 | Both map to line 0; block 0 replaced by block 4 (tag 1) | Pass |
| TC05 | Fully associative search | Blocks 0 and 4 coexist; hit found in last line | Pass |
| TC06 | FIFO after 0,16,32,48,0 then 64 | Block 0 replaced (oldest inserted); hit on 0 does not help | Pass |
| TC07 | LRU, same sequence | Block 1 replaced (block 0 was used again) | Pass |
| TC08 | Set-associative (2-way, 2 sets) | Block 5 -> set 1, tag 2; blocks 0,2,4 share set 0 | Pass |
| TC09 | Changing addresses/configuration | Cache contents and geometry change accordingly | Pass |
| TC10 | Reset | Cache, statistics, history empty | Pass |
Extra tests: no replacement while an empty line exists, address decomposition, manual
statistics, FIFO vs LRU difference, comparison module, parser, configuration validation, all
sample sequences on all mappings, Clear History.

**4.3 Worked results from the simulator** (64 B cache, 16 B blocks)
Sequence 0,64,0,64 : Direct 0 hits/4 misses/3 replacements; Fully 2 hits/2 misses/0.
Sequence 0,16,32,48,0,64,0,16 (fully associative): FIFO 1 hit/7 misses/3 replacements;
LRU 2 hits/6 misses/2 replacements.
Sequence 0,16,32,48,0,64,0,16,80,5,21,64 (LRU): Direct 3 hits/9 misses/5 replacements;
Fully 5/7/3; 2-way set 6/6/2 (hit ratios 25.00 %, 41.67 %, 50.00 %).
Observation: direct mapping suffers conflict misses (blocks 0 and 4 share a line); associativity
removes them. 2-way beating fully associative here is possible because LRU is not optimal
(checked by hand trace).

**4.4 Screenshots (insert your own captures)**
Figure 1: Main Cache Memory Simulator Interface. <explain>
Figure 2: Direct Mapping Simulation. <explain>
Figure 3: Fully Associative Mapping Simulation. <explain>
Figure 4: Set-Associative Mapping Simulation. <explain>
Figure 5: FIFO Replacement Demonstration. <explain>
Figure 6: LRU Replacement Demonstration. <explain>
Figure 7: Cache Hit and Miss Statistics. <explain>
Figure 8: Memory Access History. <explain>
Figure 9: Final Performance Comparison. <explain, use numbers shown on YOUR screen>

## CONCLUSION
The simulator correctly models direct, fully associative and set-associative mapping with
FIFO and LRU replacement. Results are produced by the simulation logic and verified by
automated tests. The experiments show that conflict misses reduce direct-mapped performance
and that higher associativity improves hit ratio at the price of more hardware. Future work:
write policies, multi-level caches, Random/LFU replacement, trace files.

## REFERENCES
1. C. Hamacher, Z. Vranesic, S. Zaky, *Computer Organization and Embedded Systems*, McGraw-Hill.
2. M. Morris Mano, *Computer System Architecture*, Pearson.
3. W. Stallings, *Computer Organization and Architecture*, Pearson.
4. Streamlit documentation, https://docs.streamlit.io
5. Python documentation, https://docs.python.org/3/
<Replace/extend with the textbook editions used in your syllabus.>
