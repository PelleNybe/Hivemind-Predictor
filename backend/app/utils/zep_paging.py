# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""Zep Graph Pagination reading tool.

Zep of node/edge List interface usage UUID cursor pagination,
This module encapsulates automatic page turning logic (including single-page retry) and returns the complete list transparently to the caller.
"""

import time
from collections.abc import Callable, Generator
from typing import Any

from zep_cloud import InternalServerError
from zep_cloud.client import Zep

from .logger import get_logger

logger = get_logger("hivemind.zep_paging")

_DEFAULT_PAGE_SIZE = 100
_MAX_NODES = 2000
_DEFAULT_MAX_RETRIES = 3
_DEFAULT_RETRY_DELAY = 2.0  # seconds, doubles each retry


def _fetch_page_with_retry(
    api_call: Callable[..., list[Any]],
    *args: Any,
    max_retries: int = _DEFAULT_MAX_RETRIES,
    retry_delay: float = _DEFAULT_RETRY_DELAY,
    page_description: str = "page",
    **kwargs: Any,
) -> list[Any]:
    """Single page request, exponential backoff and retry when failed. Retry network only/IOClass transient error."""
    if max_retries < 1:
        raise ValueError("max_retries must be >= 1")

    last_exception: Exception | None = None
    delay = retry_delay

    for attempt in range(max_retries):
        try:
            return api_call(*args, **kwargs)
        except (ConnectionError, TimeoutError, OSError, InternalServerError) as e:
            last_exception = e
            if attempt < max_retries - 1:
                logger.warning(
                    f"Zep {page_description} attempt {attempt + 1} failed: {str(e)[:100]}, retrying in {delay:.1f}s..."
                )
                time.sleep(delay)
                delay *= 2
            else:
                logger.error(
                    f"Zep {page_description} failed after {max_retries} attempts: {str(e)}"
                )

    assert last_exception is not None
    raise last_exception


def stream_all_nodes(
    client: Zep,
    graph_id: str,
    page_size: int = _DEFAULT_PAGE_SIZE,
    max_items: int = _MAX_NODES,
    max_retries: int = _DEFAULT_MAX_RETRIES,
    retry_delay: float = _DEFAULT_RETRY_DELAY,
) -> Generator[Any, None, None]:
    """Get graph nodes as a generator, yielding items incrementally to avoid loading all into memory."""
    cursor: str | None = None
    page_num = 0
    yielded_count = 0

    while True:
        kwargs: dict[str, Any] = {"limit": page_size}
        if cursor is not None:
            kwargs["uuid_cursor"] = cursor

        page_num += 1
        batch = _fetch_page_with_retry(
            client.graph.node.get_by_graph_id,
            graph_id,
            max_retries=max_retries,
            retry_delay=retry_delay,
            page_description=f"fetch nodes page {page_num} (graph={graph_id})",
            **kwargs,
        )
        if not batch:
            break

        for item in batch:
            yield item
            yielded_count += 1
            if yielded_count >= max_items:
                logger.warning(
                    f"Node count reached limit ({max_items}), stopping pagination for graph {graph_id}"
                )
                return

        if len(batch) < page_size:
            break

        cursor = getattr(batch[-1], "uuid_", None) or getattr(batch[-1], "uuid", None)
        if cursor is None:
            logger.warning(
                f"Node missing uuid field, stopping pagination at {yielded_count} nodes"
            )
            break


def fetch_all_nodes(
    client: Zep,
    graph_id: str,
    page_size: int = _DEFAULT_PAGE_SIZE,
    max_items: int = _MAX_NODES,
    max_retries: int = _DEFAULT_MAX_RETRIES,
    retry_delay: float = _DEFAULT_RETRY_DELAY,
) -> list[Any]:
    """Get graph nodes in pages, return at most max_items bars (default 2000). Each page request comes with its own retry."""
    return list(
        stream_all_nodes(
            client, graph_id, page_size, max_items, max_retries, retry_delay
        )
    )


def stream_all_edges(
    client: Zep,
    graph_id: str,
    page_size: int = _DEFAULT_PAGE_SIZE,
    max_items: int = _MAX_NODES * 5,  # Allow more edges than nodes
    max_retries: int = _DEFAULT_MAX_RETRIES,
    retry_delay: float = _DEFAULT_RETRY_DELAY,
) -> Generator[Any, None, None]:
    """Get graph edges as a generator, yielding items incrementally to avoid loading all into memory."""
    cursor: str | None = None
    page_num = 0
    yielded_count = 0

    while True:
        kwargs: dict[str, Any] = {"limit": page_size}
        if cursor is not None:
            kwargs["uuid_cursor"] = cursor

        page_num += 1
        batch = _fetch_page_with_retry(
            client.graph.edge.get_by_graph_id,
            graph_id,
            max_retries=max_retries,
            retry_delay=retry_delay,
            page_description=f"fetch edges page {page_num} (graph={graph_id})",
            **kwargs,
        )
        if not batch:
            break

        for item in batch:
            yield item
            yielded_count += 1
            if yielded_count >= max_items:
                logger.warning(
                    f"Edge count reached limit ({max_items}), stopping pagination for graph {graph_id}"
                )
                return

        if len(batch) < page_size:
            break

        cursor = getattr(batch[-1], "uuid_", None) or getattr(batch[-1], "uuid", None)
        if cursor is None:
            logger.warning(
                f"Edge missing uuid field, stopping pagination at {yielded_count} edges"
            )
            break


def fetch_all_edges(
    client: Zep,
    graph_id: str,
    page_size: int = _DEFAULT_PAGE_SIZE,
    max_retries: int = _DEFAULT_MAX_RETRIES,
    retry_delay: float = _DEFAULT_RETRY_DELAY,
) -> list[Any]:
    """Get all the edges of the graph in pages and return the complete list. Each page request comes with its own retry."""
    return list(
        stream_all_edges(
            client, graph_id, page_size, _MAX_NODES * 5, max_retries, retry_delay
        )
    )
