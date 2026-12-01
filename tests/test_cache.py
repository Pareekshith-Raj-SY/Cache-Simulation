"""Automated tests TC01-TC10 plus extra checks.

Default geometry used in hand calculations:
    cache = 64 bytes, block = 16 bytes  ->  4 cache lines
    address 0..15 = block 0, 16..31 = block 1, 32..47 = block 2, ...
Run with:  python -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cache_sim import (Cache, CacheConfig, parse_address, parse_address_list,
                       compare_mappings, generate_samples)


def make(mapping, policy="LRU", ways=2, size=64, block=16):
    return Cache(CacheConfig(size, block, mapping, ways, policy))


class TestRequiredCases(unittest.TestCase):

    def test_TC01_first_access_is_miss(self):
        for m in ("direct", "fully", "set"):
            c = make(m)
            r = c.access(0)
            self.assertFalse(r.hit, m)
            self.assertEqual((c.stats.hits, c.stats.misses), (0, 1))

    def test_TC02_repeat_access_is_hit(self):
        for m in ("direct", "fully", "set"):
            c = make(m)
            c.access(5)
            r = c.access(9)          # same block 0 (different offset)
            self.assertTrue(r.hit, m)
            self.assertEqual((c.stats.hits, c.stats.misses), (1, 1))

    def test_TC03_different_blocks_update_cache(self):
        c = make("direct")
        c.run([0, 16, 32])           # blocks 0,1,2 -> lines 0,1,2
        lines = c.lines
        self.assertEqual([l.block for l in lines[:3]], [0, 1, 2])
        self.assertEqual([l.valid for l in lines], [True, True, True, False])
        self.assertEqual([l.tag for l in lines[:3]], [0, 0, 0])

    def test_TC04_direct_conflict_replaces(self):
        c = make("direct")
        c.access(0)                  # block 0 -> line 0
        r = c.access(64)             # block 4 -> line 0 (4 % 4)
        self.assertFalse(r.hit)
        self.assertEqual(r.line_index, 0)
        self.assertEqual(r.tag, 1)   # 4 // 4
        self.assertEqual(r.replaced_block, 0)
        self.assertEqual(c.lines[0].block, 4)
        self.assertFalse(c.access(0).hit)   # block 0 was evicted
        self.assertEqual(c.stats.replacements, 2)
        self.assertEqual(c.policy.name, "N/A")

    def test_TC05_fully_associative_searches_all_lines(self):
        c = make("fully")
        c.run([0, 64])               # blocks 0 and 4 coexist (conflict in direct)
        self.assertEqual(c.stats.replacements, 0)
        self.assertTrue(c.access(0).hit)
        self.assertTrue(c.access(64).hit)
        c2 = make("fully")
        c2.run([0, 16, 32, 48])      # fill all 4 lines
        r = c2.access(48 + 5)        # found in the LAST line
        self.assertTrue(r.hit)
        self.assertEqual(r.line_index, 3)
        self.assertEqual(c2.config.num_sets, 1)

    def test_TC06_fifo_replaces_oldest_inserted(self):
        c = make("fully", "FIFO")
        c.run([0, 16, 32, 48])       # blocks 0,1,2,3 inserted in that order
        self.assertTrue(c.access(0).hit)   # hit must NOT protect block 0
        r = c.access(64)             # block 4 -> replaces oldest = block 0
        self.assertFalse(r.hit)
        self.assertEqual(r.replaced_block, 0)
        self.assertEqual(c.eviction_order(0), [1, 2, 3, 4])

    def test_TC07_lru_replaces_least_recently_used(self):
        c = make("fully", "LRU")
        c.run([0, 16, 32, 48])
        self.assertTrue(c.access(0).hit)   # block 0 becomes most recent
        r = c.access(64)             # block 4 -> replaces LRU = block 1
        self.assertEqual(r.replaced_block, 1)
        self.assertEqual(c.eviction_order(0), [2, 3, 0, 4])

    def test_TC08_set_associative_selects_correct_set(self):
        c = make("set", "LRU", ways=2)     # 4 lines / 2 ways = 2 sets
        self.assertEqual(c.config.num_sets, 2)
        r = c.access(5 * 16)         # block 5 -> set 1, tag 2
        self.assertEqual((r.block, r.set_index, r.tag), (5, 1, 2))
        self.assertIn(r.line_index, (2, 3))      # set 1 owns lines 2,3
        r = c.access(2 * 16)         # block 2 -> set 0, tag 1
        self.assertEqual((r.set_index, r.tag), (0, 1))
        self.assertIn(r.line_index, (0, 1))
        # blocks 0,2,4 all map to set 0; 2 ways -> third one replaces
        c = make("set", "FIFO", ways=2)
        c.run([0, 2 * 16, 4 * 16])
        self.assertEqual(c.history[-1].replaced_block, 0)
        self.assertEqual(c.history[-1].set_index, 0)

    def test_TC09_changing_addresses_updates_simulator(self):
        c = make("direct")
        a = parse_address("0x10", 10)          # 16
        b = parse_address("32", 10)
        self.assertEqual((a, b), (16, 32))
        c.access(a)
        before = [l.block for l in c.lines]
        c.access(b)
        after = [l.block for l in c.lines]
        self.assertNotEqual(before, after)
        self.assertEqual(after[:3], [None, 1, 2])
        # new configuration -> different geometry
        c2 = Cache(CacheConfig(128, 16, "direct"))
        self.assertEqual(len(c2.lines), 8)
        self.assertEqual(c2.access(128).line_index, 0)   # block 8 % 8

    def test_TC10_reset_clears_everything(self):
        c = make("set")
        c.run([0, 16, 32, 0, 64, 80])
        self.assertGreater(c.stats.total, 0)
        c.reset()
        self.assertEqual((c.stats.total, c.stats.hits, c.stats.misses,
                          c.stats.replacements), (0, 0, 0, 0))
        self.assertEqual(c.history, [])
        self.assertIsNone(c.last_result)
        self.assertFalse(any(l.valid for l in c.lines))
        self.assertFalse(c.access(0).hit)       # cold again


class TestExtraChecks(unittest.TestCase):

    def test_no_replacement_while_empty_line_available(self):
        for m in ("fully", "set"):
            for p in ("FIFO", "LRU"):
                c = make(m, p)
                c.run([0, 16, 32, 48])           # exactly fills 4 lines
                self.assertEqual(c.stats.replacements, 0, (m, p))

    def test_address_decomposition(self):
        c = make("set", ways=2)                  # 2 sets, block 16
        block, offset, s, tag = c.decompose(0x57)   # 87
        self.assertEqual((block, offset, s, tag), (5, 7, 1, 2))
        d = make("direct")                       # 4 lines
        self.assertEqual(d.decompose(87), (5, 7, 1, 1))

    def test_statistics_manual_sequence(self):
        seq = [0, 64, 0, 64]                     # blocks 0,4,0,4
        d = make("direct"); d.run(seq)
        self.assertEqual((d.stats.hits, d.stats.misses, d.stats.replacements),
                         (0, 4, 3))
        f = make("fully"); f.run(seq)
        self.assertEqual((f.stats.hits, f.stats.misses, f.stats.replacements),
                         (2, 2, 0))
        self.assertAlmostEqual(f.stats.hit_ratio, 50.0)
        self.assertAlmostEqual(f.stats.miss_ratio, 50.0)
        s = make("set"); s.run(seq)              # 2 ways: 0 and 4 share set 0
        self.assertEqual((s.stats.hits, s.stats.misses), (2, 2))

    def test_fifo_and_lru_differ(self):
        seq = [0, 16, 32, 48, 0, 64, 0, 16]
        f = make("fully", "FIFO"); f.run(seq)
        l = make("fully", "LRU"); l.run(seq)
        # FIFO: 0 evicted by block 4 -> access 0 misses, then 1 evicted...
        self.assertEqual([r.hit for r in f.history],
                         [False] * 4 + [True, False, False, False])
        # LRU: 1 evicted by block 4 -> 0 hits, 1 misses
        self.assertEqual([r.hit for r in l.history],
                         [False] * 4 + [True, False, True, False])

    def test_compare_same_capacity(self):
        rows = compare_mappings([0, 64, 0, 64], 64, 16, ways=2, policy="LRU")
        self.assertEqual([r["Hits"] for r in rows], [0, 2, 2])
        self.assertEqual([r["Replacements"] for r in rows], [3, 0, 0])
        self.assertTrue(all(r["Total Accesses"] == 4 for r in rows))

    def test_parser(self):
        self.assertEqual(parse_address("255"), 255)
        self.assertEqual(parse_address("FF", 16), 255)
        self.assertEqual(parse_address("0xff"), 255)
        self.assertEqual(parse_address("ffh"), 255)
        self.assertEqual(parse_address_list("0, 4 8;0x10\n32", 10),
                         [0, 4, 8, 16, 32])
        for bad in ("abc", "-4", "12.5", "0xZZ", ""):
            with self.assertRaises(ValueError):
                parse_address(bad)
        with self.assertRaises(ValueError):
            parse_address_list("1 2 xyz")

    def test_config_validation(self):
        with self.assertRaises(ValueError):
            CacheConfig(100, 16)                  # not a multiple
        with self.assertRaises(ValueError):
            CacheConfig(64, 16, "set", 3)         # 3 does not divide 4
        with self.assertRaises(ValueError):
            CacheConfig(64, 16, "fully", policy="MRU")
        self.assertEqual(CacheConfig(64, 16, "direct").num_sets, 4)
        self.assertEqual(CacheConfig(64, 16, "fully").num_sets, 1)

    def test_samples_run_on_every_mapping(self):
        for m in ("direct", "fully", "set"):
            cfg = CacheConfig(128, 16, m, 2, "FIFO")
            for name, seq in generate_samples(cfg).items():
                c = Cache(cfg)
                c.run(seq)
                self.assertEqual(c.stats.total, len(seq), name)
                self.assertEqual(c.stats.hits + c.stats.misses, len(seq))

    def test_clear_history_keeps_cache_and_stats(self):
        c = make("direct")
        c.run([0, 16])
        c.clear_history()
        self.assertEqual(c.history, [])
        self.assertEqual(c.stats.total, 2)
        self.assertTrue(c.lines[0].valid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
