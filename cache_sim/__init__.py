"""Cache Memory Mapping Simulator - core package (no UI code in here)."""
from .address import parse_address, parse_address_list
from .cache import Cache, CacheConfig, AccessResult, CacheLine
from .stats import CacheStats
from .compare import compare_mappings, explain_comparison
from .samples import generate_samples

__all__ = [
    "parse_address", "parse_address_list", "Cache", "CacheConfig",
    "AccessResult", "CacheLine", "CacheStats", "compare_mappings",
    "explain_comparison", "generate_samples",
]
