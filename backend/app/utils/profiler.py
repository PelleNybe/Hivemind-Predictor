# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

import time
import functools
from app.utils.logger import get_logger

logger = get_logger("hivemind.profiler")


def profile_time(func):
    """Decorator to measure the execution time of a function."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        logger.info(
            f"⚡ Performance: [Performance] {func.__name__} executed in {execution_time:.4f} seconds."
        )
        return result

    return wrapper


def profile_time_async(func):
    """Decorator to measure the execution time of an async function."""

    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = await func(*args, **kwargs)
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        logger.info(
            f"⚡ Performance: [Performance] {func.__name__} executed in {execution_time:.4f} seconds."
        )
        return result

    return wrapper
