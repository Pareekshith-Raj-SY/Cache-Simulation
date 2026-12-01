"""Performance statistics. Every number comes from recorded accesses."""
from dataclasses import dataclass


@dataclass
class CacheStats:
    total: int = 0
    hits: int = 0
    misses: int = 0
    replacements: int = 0

    def record(self, hit, replaced):
        self.total += 1
        if hit:
            self.hits += 1
        else:
            self.misses += 1
        if replaced:
            self.replacements += 1

    @property
    def hit_ratio(self):
        """Hit ratio in percent (0 when there are no accesses)."""
        return 100.0 * self.hits / self.total if self.total else 0.0

    @property
    def miss_ratio(self):
        return 100.0 * self.misses / self.total if self.total else 0.0

    def reset(self):
        self.total = self.hits = self.misses = self.replacements = 0
