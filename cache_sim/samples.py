"""Sample memory access sequences generated for the current configuration."""
import random


def generate_samples(cfg):
    bs, cs, lines = cfg.block_size, cfg.cache_size, cfg.num_lines
    blk = lambda b: b * bs
    samples = {}
    samples["Locality demo (reuse nearby addresses)"] = [
        0, bs // 2, bs, bs + 1, 0, 2 * bs, 3 * bs, 1, bs, 2 * bs]
    samples["Conflict demo (blocks that share a line/set)"] = [
        0, cs, 0, cs, 0, cs]
    seq = [blk(b) for b in range(lines)]
    seq += [blk(0), blk(lines), blk(0), blk(1)]
    samples["FIFO vs LRU demo (fill cache, re-use block 0, add new block)"] = seq
    samples["Loop over a small array (3 passes)"] = \
        [blk(b) + o for _ in range(3) for b in range(min(4, lines))
         for o in (0, bs // 2)]
    rnd = random.Random(42)
    samples["Pseudo-random (seed 42, 20 accesses)"] = [
        rnd.randrange(0, cs * 4) for _ in range(20)]
    samples["Sequential scan (2 x cache size)"] = list(range(0, cs * 2, bs))
    return samples
