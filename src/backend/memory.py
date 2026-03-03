import gc
import psutil
import os

def collect():
    """
    Force an immediate garbage collection cycle.
    Should be called after memory-heavy operations like Playwright or LLM usage.
    """
    collected = gc.collect()
    print(f"[Memory] Garbage collector freed {collected} objects.")

def print_memory_usage():
    """
    Helper to print the current memory usage of the Python process.
    """
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()
    # Convert bytes to MB
    rss_mb = mem_info.rss / (1024 * 1024)
    print(f"[Memory] Current Process RSS: {rss_mb:.2f} MB")
