"""
Simple test script for the multi-tier caching system.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from fs_explorer.cache_config import load_cache_config
from fs_explorer.cache import MultiTierCache


async def test_cache_system():
    """Test basic cache functionality."""
    print("Testing Multi-Tier Cache System")
    print("=" * 60)

    # Load configuration
    print("\n1. Loading configuration...")
    config = load_cache_config()
    print(f"   [OK] Cache enabled: {config.enabled}")
    print(f"   [OK] TTL: {config.ttl_seconds}s")
    print(f"   [OK] L1: {config.l1_max_entries} entries, {config.l1_max_size_mb} MB")
    print(f"   [OK] L2: {config.l2_max_entries} entries, {config.l2_max_size_mb} MB")
    print(f"   [OK] L3 enabled: {config.l3_enabled}, threshold: {config.l3_similarity_threshold}")

    # Initialize cache
    print("\n2. Initializing cache system...")
    cache_db_path = Path(".cache/test_cache.db")
    cache_db_path.parent.mkdir(parents=True, exist_ok=True)

    cache_system = MultiTierCache(config, str(cache_db_path))
    await cache_system.initialize()
    print("   [OK] Cache system initialized")

    # Test cache put
    print("\n3. Testing cache storage...")
    test_query = "What is the purchase price?"
    test_folder = "."
    test_result = {
        "final_result": "The purchase price is $10 million.",
        "stats": {
            "steps": 5,
            "tokens": 1000,
        }
    }

    await cache_system.put(test_query, test_folder, test_result, tokens_used=1000)
    print(f"   [OK] Stored result for query: '{test_query}'")

    # Test cache get (L1 hit)
    print("\n4. Testing cache retrieval (L1)...")
    result = await cache_system.get(test_query, test_folder)
    if result:
        entry, level = result
        print(f"   [OK] Cache hit at level: {level}")
        print(f"   [OK] Tokens saved: {entry.tokens_saved}")
        print(f"   [OK] Age: {entry.age_seconds():.2f}s")
    else:
        print("   [FAIL] Cache miss (unexpected)")
        return

    # Test cache stats
    print("\n5. Getting cache statistics...")
    stats = await cache_system.get_stats()
    print(f"   [OK] L1 hits: {stats.l1.hits}, misses: {stats.l1.misses}")
    print(f"   [OK] L2 hits: {stats.l2.hits}, misses: {stats.l2.misses}")
    print(f"   [OK] L3 hits: {stats.l3.hits}, misses: {stats.l3.misses}")
    print(f"   [OK] Overall hit rate: {stats.hit_rate:.1%}")
    print(f"   [OK] Total tokens saved: {stats.total_tokens_saved}")
    print(f"   [OK] Total cost saved: ${stats.total_cost_saved:.6f}")

    # Test cache invalidation
    print("\n6. Testing cache invalidation...")
    counts = await cache_system.invalidate()
    print(f"   [OK] Invalidated {counts['l1']} L1 entries, {counts['l2']} L2 entries")

    # Verify cache is empty
    result = await cache_system.get(test_query, test_folder)
    if not result:
        print("   [OK] Cache successfully cleared")
    else:
        print("   [FAIL] Cache not cleared (unexpected)")
        return

    print("\n" + "=" * 60)
    print("All tests passed!")
    print("\nCache database location:", cache_db_path)


if __name__ == "__main__":
    asyncio.run(test_cache_system())
