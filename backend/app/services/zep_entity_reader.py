# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

# -----------------------------------------------------------------------------
# Attribution Notice:
# This module integrates with the Zep Cloud platform for knowledge graph
# and entity processing.
# -----------------------------------------------------------------------------

"""
ZepEntity reading and filtering service
fromZepRead nodes from the graph and filter out nodes that match predefined entity types
"""

import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Any, List, Optional, Set, Callable, TypeVar  # noqa: E402
from dataclasses import dataclass, field  # noqa: E402

from zep_cloud.client import Zep  # noqa: E402

from ..config import Config  # noqa: E402
from ..utils.logger import get_logger  # noqa: E402
from ..utils.zep_paging import (
    fetch_all_nodes,
    fetch_all_edges,
    stream_all_nodes,
    stream_all_edges,
)  # noqa: E402

logger = get_logger("hivemind.zep_entity_reader")

# for generic return types
T = TypeVar("T")


@dataclass
class EntityNode:
    """Entity node data structure"""

    uuid: str
    name: str
    labels: List[str]
    summary: str
    attributes: Dict[str, Any]
    # Relevant side information
    related_edges: List[Dict[str, Any]] = field(default_factory=list)
    # Related other node information
    related_nodes: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "uuid": self.uuid,
            "name": self.name,
            "labels": self.labels,
            "summary": self.summary,
            "attributes": self.attributes,
            "related_edges": self.related_edges,
            "related_nodes": self.related_nodes,
        }

    def get_entity_type(self) -> Optional[str]:
        """Get the entity type (excluding the defaultEntityLabel)"""
        for label in self.labels:
            if label not in ["Entity", "Node"]:
                return label
        return None


@dataclass
class FilteredEntities:
    """Filtered entity collection"""

    entities: List[EntityNode]
    entity_types: Set[str]
    total_count: int
    filtered_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entities": [e.to_dict() for e in self.entities],
            "entity_types": list(self.entity_types),
            "total_count": self.total_count,
            "filtered_count": self.filtered_count,
        }


class ZepEntityReader:
    """
    ZepEntity reading and filtering service

    Main functions:
    1. fromZepRead all nodes in the graph
    2. Filter out nodes matching predefined entity types (LabelsNot justEntitynode)
    3. Get the relevant edge and associated node information of each entity
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or Config.ZEP_API_KEY
        if not self.api_key:
            raise ValueError("ZEP_API_KEY Not configured")

        self.client = Zep(api_key=self.api_key)

    def _call_with_retry(
        self,
        func: Callable[[], T],
        operation_name: str,
        max_retries: int = 3,
        initial_delay: float = 2.0,
    ) -> T:
        """
        With retry mechanismZep APIcall

        Args:
            func: function to be executed (parameterlesslambdaorcallable
            operation_name: Operation name, used for logging
            max_retries: Maximum number of retries (default3times, that is, the most attempts3Second-rate)
            initial_delay: Initial delay seconds

        Returns:
            APICall result
        """
        last_exception = None
        delay = initial_delay

        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                last_exception = e
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Zep {operation_name} No. {attempt + 1} failed attempts: {str(e)[:100]}, "
                        f"{delay:.1f}Try again in seconds..."
                    )
                    time.sleep(delay)
                    delay *= 2  # Exponential save
                else:
                    logger.error(
                        f"Zep {operation_name} exist {max_retries} Still failed after attempts: {str(e)}"
                    )

        raise last_exception

    def get_all_nodes(self, graph_id: str) -> List[Dict[str, Any]]:
        """
        Get all nodes of the graph (get in pages)

        Args:
            graph_id: AtlasID

        Returns:
            node list
        """
        logger.info(f"Get map {graph_id} all nodes of...")

        nodes = fetch_all_nodes(self.client, graph_id)

        nodes_data = []
        for node in nodes:
            nodes_data.append(
                {
                    "uuid": getattr(node, "uuid_", None) or getattr(node, "uuid", ""),
                    "name": node.name or "",
                    "labels": node.labels or [],
                    "summary": node.summary or "",
                    "attributes": node.attributes or {},
                }
            )

        logger.info(f"Obtained in total {len(nodes_data)} nodes")
        return nodes_data

    def get_all_edges(self, graph_id: str) -> List[Dict[str, Any]]:
        """
        Get all edges of the graph (get in pages)

        Args:
            graph_id: AtlasID

        Returns:
            edge list
        """
        logger.info(f"Get map {graph_id} all sides of...")

        edges = fetch_all_edges(self.client, graph_id)

        edges_data = []
        for edge in edges:
            edges_data.append(
                {
                    "uuid": getattr(edge, "uuid_", None) or getattr(edge, "uuid", ""),
                    "name": edge.name or "",
                    "fact": edge.fact or "",
                    "source_node_uuid": edge.source_node_uuid,
                    "target_node_uuid": edge.target_node_uuid,
                    "attributes": edge.attributes or {},
                }
            )

        logger.info(f"Obtained in total {len(edges_data)} strip edge")
        return edges_data

    def get_node_edges(self, node_uuid: str) -> List[Dict[str, Any]]:
        """
        Get all relevant edges of the specified node (with retry mechanism)

        Args:
            node_uuid: nodeUUID

        Returns:
            edge list
        """
        try:
            # Call using retry mechanismZep API
            edges = self._call_with_retry(
                func=lambda: self.client.graph.node.get_entity_edges(
                    node_uuid=node_uuid
                ),
                operation_name=f"Get node edges(node={node_uuid[:8]}...)",
            )

            edges_data = []
            for edge in edges:
                edges_data.append(
                    {
                        "uuid": getattr(edge, "uuid_", None)
                        or getattr(edge, "uuid", ""),
                        "name": edge.name or "",
                        "fact": edge.fact or "",
                        "source_node_uuid": edge.source_node_uuid,
                        "target_node_uuid": edge.target_node_uuid,
                        "attributes": edge.attributes or {},
                    }
                )

            return edges_data
        except Exception as e:
            logger.warning(f"Get node {node_uuid} The edge fails: {str(e)}")
            return []

    def filter_defined_entities(
        self,
        graph_id: str,
        defined_entity_types: Optional[List[str]] = None,
        enrich_with_edges: bool = True,
    ) -> FilteredEntities:
        """
        Filter out nodes matching predefined entity types

        Filter logic:
        - If the node'sLabelsonly one"Entity", indicating that this entity does not conform to our predefined type, skip
        - If the node'sLabelsContains except"Entity"and"Node"Tags other than the description match the predefined type and are reserved

        Args:
            graph_id: AtlasID
            defined_entity_types: List of predefined entity types (optional, only keep these types if provided)
            enrich_with_edges: Whether to obtain the relevant edge information of each entity

        Returns:
            FilteredEntities: Filtered entity collection
        """
        logger.info(f"Start filtering spectra {graph_id} entity...")

        # ⚡ Performance: Prevent massive memory spikes by using streaming generator for nodes
        # instead of loading the entire graph into memory at once
        filtered_entities = []
        entity_types_found = set()
        total_count = 0

        # Create a dictionary to hold the filtered raw nodes first
        filtered_raw_nodes = []

        for node in stream_all_nodes(self.client, graph_id):
            total_count += 1
            labels = getattr(node, "labels", []) or []

            # Filter logic:LabelsMust contain except"Entity"and"Node"tags outside
            custom_labels = [lbl for lbl in labels if lbl not in ["Entity", "Node"]]

            if not custom_labels:
                # Only default labels, skip
                continue

            # If a predefined type is specified, checks for a match
            if defined_entity_types:
                matching_labels = [
                    lbl for lbl in custom_labels if lbl in defined_entity_types
                ]
                if not matching_labels:
                    continue
                entity_type = matching_labels[0]
            else:
                entity_type = custom_labels[0]

            entity_types_found.add(entity_type)

            # Store just the ones we care about
            filtered_raw_nodes.append(
                {
                    "uuid": getattr(node, "uuid_", None) or getattr(node, "uuid", ""),
                    "name": node.name or "",
                    "labels": labels,
                    "summary": node.summary or "",
                    "attributes": node.attributes or {},
                    "entity_type": entity_type,
                }
            )

        # Get edges only if enriching, and process them in a memory-efficient way
        edges_by_node = {}
        if enrich_with_edges and filtered_raw_nodes:
            # Create a set of UUIDs we actually care about to filter edges on the fly
            relevant_uuids = {n["uuid"] for n in filtered_raw_nodes}

            # ⚡ Performance: Stream edges instead of fetching all into a massive array
            for edge in stream_all_edges(self.client, graph_id):
                source = getattr(edge, "source_node_uuid", "")
                target = getattr(edge, "target_node_uuid", "")

                # Only keep edges that connect to at least one of our filtered entities
                if source in relevant_uuids or target in relevant_uuids:
                    edge_dict = {
                        "name": getattr(edge, "name", ""),
                        "fact": getattr(edge, "fact", ""),
                        "source_node_uuid": source,
                        "target_node_uuid": target,
                    }
                    if source:
                        if source not in edges_by_node:
                            edges_by_node[source] = []
                        edges_by_node[source].append(edge_dict)
                    if target and source != target:
                        if target not in edges_by_node:
                            edges_by_node[target] = []
                        edges_by_node[target].append(edge_dict)

        all_related_node_uuids = set()

        for node_dict in filtered_raw_nodes:
            # Create entity node object
            entity = EntityNode(
                uuid=node_dict["uuid"],
                name=node_dict["name"],
                labels=node_dict["labels"],
                summary=node_dict["summary"],
                attributes=node_dict["attributes"],
            )

            # Get related edges and nodes
            if enrich_with_edges:
                related_edges = []
                related_node_uuids = set()

                node_edges = edges_by_node.get(node["uuid"], [])
                for edge in node_edges:
                    if edge["source_node_uuid"] == node["uuid"]:
                        related_edges.append(
                            {
                                "direction": "outgoing",
                                "edge_name": edge["name"],
                                "fact": edge["fact"],
                                "target_node_uuid": edge["target_node_uuid"],
                            }
                        )
                        related_node_uuids.add(edge["target_node_uuid"])
                        all_related_node_uuids.add(edge["target_node_uuid"])
                    elif edge["target_node_uuid"] == node["uuid"]:
                        related_edges.append(
                            {
                                "direction": "incoming",
                                "edge_name": edge["name"],
                                "fact": edge["fact"],
                                "source_node_uuid": edge["source_node_uuid"],
                            }
                        )
                        related_node_uuids.add(edge["source_node_uuid"])
                        all_related_node_uuids.add(edge["source_node_uuid"])

                entity.related_edges = related_edges
                setattr(entity, "_temp_related_uuids", related_node_uuids)

            filtered_entities.append(entity)

        if enrich_with_edges and filtered_entities:
            fetched_nodes_map = {}
            valid_uuids = [u for u in all_related_node_uuids if u]

            def fetch_node(uuid_):
                try:
                    rel_node = self._call_with_retry(
                        func=lambda: self.client.graph.node.get(uuid_=uuid_),
                        operation_name=f"Get related node details(uuid={uuid_[:8]}...)",
                    )
                    if rel_node:
                        return {
                            "uuid": getattr(rel_node, "uuid_", None)
                            or getattr(rel_node, "uuid", ""),
                            "name": rel_node.name or "",
                            "labels": rel_node.labels or [],
                            "summary": rel_node.summary or "",
                        }
                except Exception as ex:
                    logger.warning(f"Failed to fetch related node {uuid_}: {str(ex)}")
                return None

            with ThreadPoolExecutor(max_workers=10) as executor:
                fetched_results = executor.map(fetch_node, valid_uuids)
                for res in fetched_results:
                    if res:
                        fetched_nodes_map[res["uuid"]] = res

            for entity in filtered_entities:
                if hasattr(entity, "_temp_related_uuids"):
                    related_nodes = []
                    for related_uuid in entity._temp_related_uuids:
                        if related_uuid in fetched_nodes_map:
                            related_nodes.append(fetched_nodes_map[related_uuid])
                    entity.related_nodes = related_nodes
                    delattr(entity, "_temp_related_uuids")

        logger.info(
            f"Screening completed: total node {total_count}, Eligible {len(filtered_entities)}, "
            f"Entity type: {entity_types_found}"
        )

        return FilteredEntities(
            entities=filtered_entities,
            entity_types=entity_types_found,
            total_count=total_count,
            filtered_count=len(filtered_entities),
        )

    def get_entity_with_context(
        self, graph_id: str, entity_uuid: str
    ) -> Optional[EntityNode]:
        """
        Get a single entity and its complete context (edges and associated nodes, with retry mechanism)

        Args:
            graph_id: AtlasID
            entity_uuid: entityUUID

        Returns:
            EntityNodeorNone
        """
        try:
            # Use retry mechanism to get nodes
            node = self._call_with_retry(
                func=lambda: self.client.graph.node.get(uuid_=entity_uuid),
                operation_name=f"Get node details(uuid={entity_uuid[:8]}...)",
            )

            if not node:
                return None

            # Get the edges of a node
            edges = self.get_node_edges(entity_uuid)

            # Process related edges and collect related node UUIDs
            related_edges = []
            related_node_uuids = set()

            for edge in edges:
                if edge["source_node_uuid"] == entity_uuid:
                    related_edges.append(
                        {
                            "direction": "outgoing",
                            "edge_name": edge["name"],
                            "fact": edge["fact"],
                            "target_node_uuid": edge["target_node_uuid"],
                        }
                    )
                    related_node_uuids.add(edge["target_node_uuid"])
                else:
                    related_edges.append(
                        {
                            "direction": "incoming",
                            "edge_name": edge["name"],
                            "fact": edge["fact"],
                            "source_node_uuid": edge["source_node_uuid"],
                        }
                    )
                    related_node_uuids.add(edge["source_node_uuid"])

            # Get associated node information efficiently by targeted fetch
            related_nodes = []

            def fetch_node(uuid_):
                try:
                    rel_node = self._call_with_retry(
                        func=lambda: self.client.graph.node.get(uuid_=uuid_),
                        operation_name=f"Get related node details(uuid={uuid_[:8]}...)",
                    )
                    if rel_node:
                        return {
                            "uuid": getattr(rel_node, "uuid_", None)
                            or getattr(rel_node, "uuid", ""),
                            "name": rel_node.name or "",
                            "labels": rel_node.labels or [],
                            "summary": rel_node.summary or "",
                        }
                except Exception as ex:
                    logger.warning(f"Failed to fetch related node {uuid_}: {str(ex)}")
                return None

            valid_uuids = [u for u in related_node_uuids if u]
            with ThreadPoolExecutor(max_workers=10) as executor:
                fetched_nodes = executor.map(fetch_node, valid_uuids)
                for node_data in fetched_nodes:
                    if node_data:
                        related_nodes.append(node_data)

            return EntityNode(
                uuid=getattr(node, "uuid_", None) or getattr(node, "uuid", ""),
                name=node.name or "",
                labels=node.labels or [],
                summary=node.summary or "",
                attributes=node.attributes or {},
                related_edges=related_edges,
                related_nodes=related_nodes,
            )

        except Exception as e:
            logger.error(f"Get entity {entity_uuid} fail: {str(e)}")
            return None

    def get_entities_by_type(
        self, graph_id: str, entity_type: str, enrich_with_edges: bool = True
    ) -> List[EntityNode]:
        """
        Get all entities of the specified type

        Args:
            graph_id: AtlasID
            entity_type: Entity type (e.g. "Student", "PublicFigure" wait)
            enrich_with_edges: Whether to obtain relevant side information

        Returns:
            Entity list
        """
        result = self.filter_defined_entities(
            graph_id=graph_id,
            defined_entity_types=[entity_type],
            enrich_with_edges=enrich_with_edges,
        )
        return result.entities
