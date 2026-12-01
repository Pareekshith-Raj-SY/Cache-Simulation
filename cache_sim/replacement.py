"""Replacement policies. One policy object manages ALL sets of a cache.

Each set keeps a deque of 'way' numbers ordered from the NEXT VICTIM (left)
to the newest entry (right).

* FIFO : order = insertion order. A hit does NOT change the order.
* LRU  : order = recency of use. A hit moves the way to the right end.
"""
from collections import deque


class _OrderedPolicy:
    name = "?"

    def __init__(self, num_sets):
        self.queues = [deque() for _ in range(num_sets)]

    def on_insert(self, set_index, way):
        """Called whenever a block is loaded into `way` (fresh or replaced)."""
        q = self.queues[set_index]
        if way in q:
            q.remove(way)
        q.append(way)

    def on_hit(self, set_index, way):
        raise NotImplementedError

    def victim(self, set_index):
        """Way that would be replaced next (set must be full)."""
        return self.queues[set_index][0]

    def order(self, set_index):
        """Ways from next victim to newest."""
        return list(self.queues[set_index])


class FIFOPolicy(_OrderedPolicy):
    name = "FIFO"

    def on_hit(self, set_index, way):
        pass  # FIFO ignores accesses; only insertion order matters


class LRUPolicy(_OrderedPolicy):
    name = "LRU"

    def on_hit(self, set_index, way):
        q = self.queues[set_index]
        q.remove(way)
        q.append(way)  # now the most recently used


class NoPolicy:
    """Direct mapping: every block has exactly one possible line."""
    name = "N/A"

    def __init__(self, num_sets):
        self.num_sets = num_sets

    def on_insert(self, set_index, way):
        pass

    def on_hit(self, set_index, way):
        pass

    def victim(self, set_index):
        return 0

    def order(self, set_index):
        return [0]


def make_policy(mapping, policy_name, num_sets):
    if mapping == "direct":
        return NoPolicy(num_sets)
    if policy_name == "FIFO":
        return FIFOPolicy(num_sets)
    if policy_name == "LRU":
        return LRUPolicy(num_sets)
    raise ValueError(f"Unknown replacement policy: {policy_name}")
