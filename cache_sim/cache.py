"""Core cache simulation: direct, fully associative and set-associative."""
from dataclasses import dataclass, field
from typing import List, Optional

from .replacement import make_policy
from .stats import CacheStats

MAPPINGS = ("direct", "fully", "set")
MAPPING_LABELS = {
    "direct": "Direct Mapping",
    "fully": "Fully Associative Mapping",
    "set": "Set-Associative Mapping",
}
MAX_LINES = 1024


@dataclass
class CacheConfig:
    cache_size: int            # bytes
    block_size: int            # bytes
    mapping: str = "set"       # direct | fully | set
    ways: int = 2              # only used for set-associative
    policy: str = "LRU"        # FIFO | LRU (ignored for direct)
    num_lines: int = field(init=False, default=0)
    num_sets: int = field(init=False, default=0)

    def __post_init__(self):
        if self.mapping not in MAPPINGS:
            raise ValueError(f"mapping must be one of {MAPPINGS}")
        for name in ("cache_size", "block_size"):
            v = getattr(self, name)
            if not isinstance(v, int) or v <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if self.cache_size % self.block_size:
            raise ValueError("Cache size must be a multiple of block size")
        self.num_lines = self.cache_size // self.block_size
        if self.num_lines > MAX_LINES:
            raise ValueError(f"At most {MAX_LINES} cache lines are supported")
        self.policy = str(self.policy).upper()
        if self.mapping != "direct" and self.policy not in ("FIFO", "LRU"):
            raise ValueError("policy must be FIFO or LRU")
        if self.mapping == "direct":
            self.ways = 1
        elif self.mapping == "fully":
            self.ways = self.num_lines
        else:
            if not isinstance(self.ways, int) or self.ways < 1:
                raise ValueError("ways must be a positive integer")
            if self.ways > self.num_lines or self.num_lines % self.ways:
                raise ValueError(
                    "Associativity must divide the number of cache lines")
        self.num_sets = self.num_lines // self.ways

    @property
    def policy_label(self):
        return "N/A (direct mapped)" if self.mapping == "direct" else self.policy

    @property
    def mapping_label(self):
        return MAPPING_LABELS[self.mapping]


@dataclass
class CacheLine:
    index: int
    set_index: int
    valid: bool = False
    tag: Optional[int] = None
    block: Optional[int] = None
    inserted_at: Optional[int] = None     # access number when loaded
    last_access: Optional[int] = None     # access number of last use
    last_address: Optional[int] = None


@dataclass
class AccessResult:
    access_no: int
    address: int
    block: int
    offset: int
    set_index: int
    line_index: int
    tag: int
    hit: bool
    replaced_block: Optional[int]
    policy: str
    event: str

    @property
    def replaced(self):
        return self.replaced_block is not None


class Cache:
    def __init__(self, config: CacheConfig):
        self.config = config
        self.reset()

    # ------------------------------------------------------------ state
    def reset(self):
        """Clear cache lines, replacement state, statistics and history."""
        c = self.config
        self.lines: List[CacheLine] = [
            CacheLine(index=i, set_index=i // c.ways)
            for i in range(c.num_lines)
        ]
        self.policy = make_policy(c.mapping, c.policy, c.num_sets)
        self.stats = CacheStats()
        self.history: List[AccessResult] = []
        self.last_result: Optional[AccessResult] = None

    def clear_history(self):
        """Clear only the access-history log (cache and statistics stay)."""
        self.history = []

    # ----------------------------------------------------------- access
    def decompose(self, address):
        """Return (block, offset, set_index, tag) for an address."""
        c = self.config
        block = address // c.block_size
        offset = address % c.block_size
        set_index = block % c.num_sets
        tag = block // c.num_sets
        return block, offset, set_index, tag

    def access(self, address) -> AccessResult:
        if not isinstance(address, int) or address < 0:
            raise ValueError("Address must be a non-negative integer")
        c = self.config
        n = self.stats.total + 1
        block, offset, set_index, tag = self.decompose(address)
        base = set_index * c.ways
        ways = range(c.ways)

        # 1. search every line of the selected set
        hit_way = None
        for w in ways:
            ln = self.lines[base + w]
            if ln.valid and ln.tag == tag:
                hit_way = w
                break

        if hit_way is not None:                       # ---------- HIT
            ln = self.lines[base + hit_way]
            ln.last_access, ln.last_address = n, address
            self.policy.on_hit(set_index, hit_way)
            result = AccessResult(n, address, block, offset, set_index,
                                  ln.index, tag, True, None,
                                  c.policy_label, "HIT")
        else:                                         # ---------- MISS
            empty = next((w for w in ways
                          if not self.lines[base + w].valid), None)
            replaced_block = None
            if empty is not None:                     # use empty line first
                way = empty
                event = "MISS (loaded into empty line)"
            else:                                     # set full -> replace
                way = self.policy.victim(set_index)
                replaced_block = self.lines[base + way].block
                event = "MISS (replaced block %d)" % replaced_block
            ln = self.lines[base + way]
            ln.valid, ln.tag, ln.block = True, tag, block
            ln.inserted_at = ln.last_access = n
            ln.last_address = address
            self.policy.on_insert(set_index, way)
            result = AccessResult(n, address, block, offset, set_index,
                                  ln.index, tag, False, replaced_block,
                                  c.policy_label, event)

        self.stats.record(result.hit, result.replaced)
        self.history.append(result)
        self.last_result = result
        return result

    def run(self, addresses):
        return [self.access(a) for a in addresses]

    # ------------------------------------------------------------ views
    def eviction_order(self, set_index):
        """Blocks of a set, from next victim to newest (valid lines only)."""
        base = set_index * self.config.ways
        order = self.policy.order(set_index)
        return [self.lines[base + w].block for w in order
                if self.lines[base + w].valid]

    def snapshot_rows(self):
        dash = "-"
        rows = []
        for ln in self.lines:
            v = ln.valid
            rows.append({
                "Line": ln.index,
                "Set": ln.set_index,
                "Valid": 1 if v else 0,
                "Tag": str(ln.tag) if v else dash,
                "Memory Block": str(ln.block) if v else dash,
                "Loaded At (access #)": str(ln.inserted_at) if v else dash,
                "Last Access (access #)": str(ln.last_access) if v else dash,
                "Last Address": str(ln.last_address) if v else dash,
            })
        return rows

    def history_rows(self):
        rows = []
        for r in self.history:
            rows.append({
                "Access #": r.access_no,
                "Address (Dec)": r.address,
                "Address (Hex)": "0x%X" % r.address,
                "Block": r.block,
                "Offset": r.offset,
                "Set": r.set_index,
                "Line": r.line_index,
                "Tag": r.tag,
                "Result": "HIT" if r.hit else "MISS",
                "Replaced Block": "-" if r.replaced_block is None
                else str(r.replaced_block),
                "Policy": r.policy,
            })
        return rows
