# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

# -----------------------------------------------------------------------------
# Attribution Notice:
# This module utilizes the CAMEL-OASIS simulation engine and CAMEL-AI framework
# for orchestrating multi-agent simulations on social platforms.
# -----------------------------------------------------------------------------

import secrets
from app.utils.security import sanitize_csv_field

"""
OASIS Agent Profilegenerator
# -----------------------------------------------------------------------------
# Attribution Notice:
# This module utilizes the CAMEL-OASIS simulation engine and CAMEL-AI framework
# for orchestrating multi-agent simulations on social platforms.
# -----------------------------------------------------------------------------
WillZepEntities in the graph are converted toOASISRequired for simulation platformAgent ProfileFormat

Optimization improvements:
1. callZepSearch function enriches node information twice
2. Optimize prompt words to generate very detailed characters
3. Distinguish between personal entities and abstract group entities
"""

import json  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor, TimeoutError  # noqa: E402
import re  # noqa: E402
import csv  # noqa: E402
from threading import Lock  # noqa: E402
from typing import Dict, Any, List, Optional  # noqa: E402
from dataclasses import dataclass, field  # noqa: E402
from datetime import datetime  # noqa: E402

from openai import OpenAI  # noqa: E402
from zep_cloud.client import Zep  # noqa: E402

from ..config import Config, AVAILABLE_LLMS  # noqa: E402
from ..utils.logger import get_logger  # noqa: E402
from .zep_entity_reader import EntityNode  # noqa: E402


logger = get_logger("hivemind.oasis_profile")


@dataclass
class HiveMindBaseProfile:
    """OASIS Agent Profiledata structure"""

    # Common fields
    user_id: int
    user_name: str
    name: str
    bio: str
    persona: str

    # optional fields - Redditstyle
    karma: int = 1000

    # optional fields - Twitterstyle
    friend_count: int = 100
    follower_count: int = 150
    statuses_count: int = 500

    # Additional character information
    age: Optional[int] = None
    gender: Optional[str] = None
    mbti: Optional[str] = None
    country: Optional[str] = None
    profession: Optional[str] = None
    interested_topics: List[str] = field(default_factory=list)

    # Source entity information
    source_entity_uuid: Optional[str] = None
    source_entity_type: Optional[str] = None

    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))

    def to_reddit_format(self) -> Dict[str, Any]:
        """Convert toRedditplatform format"""
        profile = {
            "user_id": self.user_id,
            "username": self.user_name,  # OASIS The library requires the field name to be username(no underline)
            "name": self.name,
            "bio": self.bio,
            "persona": self.persona,
            "karma": self.karma,
            "created_at": self.created_at,
        }

        # Add additional character information (if any)
        if self.age:
            profile["age"] = self.age
        if self.gender:
            profile["gender"] = self.gender
        if self.mbti:
            profile["mbti"] = self.mbti
        if self.country:
            profile["country"] = self.country
        if self.profession:
            profile["profession"] = self.profession
        if self.interested_topics:
            profile["interested_topics"] = self.interested_topics

        return profile

    def to_twitter_format(self) -> Dict[str, Any]:
        """Convert toTwitterplatform format"""
        profile = {
            "user_id": self.user_id,
            "username": self.user_name,  # OASIS The library requires the field name to be username(no underline)
            "name": self.name,
            "bio": self.bio,
            "persona": self.persona,
            "friend_count": self.friend_count,
            "follower_count": self.follower_count,
            "statuses_count": self.statuses_count,
            "created_at": self.created_at,
        }

        # Add additional personality information
        if self.age:
            profile["age"] = self.age
        if self.gender:
            profile["gender"] = self.gender
        if self.mbti:
            profile["mbti"] = self.mbti
        if self.country:
            profile["country"] = self.country
        if self.profession:
            profile["profession"] = self.profession
        if self.interested_topics:
            profile["interested_topics"] = self.interested_topics

        return profile

    def to_dict(self) -> Dict[str, Any]:
        """Convert to full dictionary format"""
        return {
            "user_id": self.user_id,
            "user_name": self.user_name,
            "name": self.name,
            "bio": self.bio,
            "persona": self.persona,
            "karma": self.karma,
            "friend_count": self.friend_count,
            "follower_count": self.follower_count,
            "statuses_count": self.statuses_count,
            "age": self.age,
            "gender": self.gender,
            "mbti": self.mbti,
            "country": self.country,
            "profession": self.profession,
            "interested_topics": self.interested_topics,
            "source_entity_uuid": self.source_entity_uuid,
            "source_entity_type": self.source_entity_type,
            "created_at": self.created_at,
        }


@dataclass
class OasisAgentProfile:
    """Adapter class to translate HiveMindBaseProfile into CAMEL-OASIS specific format"""

    base_profile: HiveMindBaseProfile

    @property
    def user_id(self) -> int:
        return self.base_profile.user_id

    def to_reddit_format(self) -> Dict[str, Any]:
        return self.base_profile.to_reddit_format()

    def to_twitter_format(self) -> Dict[str, Any]:
        return self.base_profile.to_twitter_format()

    def to_dict(self) -> Dict[str, Any]:
        return self.base_profile.to_dict()


class OasisProfileGenerator:
    """
    OASIS Profilegenerator

    WillZepEntities in the graph are converted toOASISrequired for simulationAgent Profile

    Optimized features:
    1. callZepGraph search capabilities for richer context
    2. Generate a very detailed profile (including basic information, professional experience, personality traits, social media behavior, etc.)
    3. Distinguish between personal entities and abstract group entities
    """

    # MBTIType list
    MBTI_TYPES = [
        "INTJ",
        "INTP",
        "ENTJ",
        "ENTP",
        "INFJ",
        "INFP",
        "ENFJ",
        "ENFP",
        "ISTJ",
        "ISFJ",
        "ESTJ",
        "ESFJ",
        "ISTP",
        "ISFP",
        "ESTP",
        "ESFP",
    ]

    # List of common countries
    COUNTRIES = [
        "USA",
        "US",
        "UK",
        "Japan",
        "Germany",
        "France",
        "Canada",
        "Australia",
        "Brazil",
        "India",
        "South Korea",
    ]

    # Personal type entity (need to generate specific personality)
    INDIVIDUAL_ENTITY_TYPES = [
        "student",
        "alumni",
        "professor",
        "person",
        "publicfigure",
        "expert",
        "faculty",
        "official",
        "journalist",
        "activist",
    ]

    # group/Institutional type entity (need to generate group representative persona)
    GROUP_ENTITY_TYPES = [
        "university",
        "governmentagency",
        "organization",
        "ngo",
        "mediaoutlet",
        "company",
        "institution",
        "group",
        "community",
    ]

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        zep_api_key: Optional[str] = None,
        graph_id: Optional[str] = None,
    ):
        self.api_key = api_key or Config.LLM_API_KEY
        self.base_url = base_url or Config.LLM_BASE_URL

        self.llm_provider = getattr(self, "llm_provider", None) or "default"
        # Override config based on provider
        if self.llm_provider and self.llm_provider in AVAILABLE_LLMS:
            provider_info = AVAILABLE_LLMS[self.llm_provider]
            self.base_url = provider_info.get("base_url", self.base_url)
            self.model_name = provider_info.get("model", self.model_name)

            # Special API key handling
            if self.llm_provider == "anthropic":
                self.api_key = Config.ANTHROPIC_API_KEY or self.api_key
            elif self.llm_provider == "groq":
                self.api_key = Config.GROQ_API_KEY or self.api_key
            elif self.llm_provider == "together":
                self.api_key = Config.TOGETHER_API_KEY or self.api_key
            elif self.llm_provider == "cohere":
                self.api_key = Config.COHERE_API_KEY or self.api_key
            elif self.llm_provider == "mistral":
                self.api_key = Config.MISTRAL_API_KEY or self.api_key
            elif self.llm_provider == "openrouter":
                self.api_key = Config.OPENROUTER_API_KEY or self.api_key
            elif self.llm_provider == "ollama":
                self.api_key = "ollama"
        self.model_name = self.model_name or model_name or Config.LLM_MODEL_NAME
        if not self.api_key and self.llm_provider != "ollama":
            raise ValueError(f"LLM_API_KEY Not configured for {self.llm_provider}")

        if self.llm_provider == "ollama" and not self.api_key:
            self.api_key = "ollama"

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

        # ZepClient used to retrieve rich context
        self.zep_api_key = zep_api_key or Config.ZEP_API_KEY
        self.zep_client = None
        self.graph_id = graph_id

        if self.zep_api_key:
            try:
                self.zep_client = Zep(api_key=self.zep_api_key)
            except Exception as e:
                logger.warning(f"ZepClient initialization failed: {e}")

    def generate_profile_from_entity(
        self, entity: EntityNode, user_id: int, use_llm: bool = True
    ) -> OasisAgentProfile:
        """
        fromZepEntity generationOASIS Agent Profile

        Args:
            entity: Zepentity node
            user_id: userID(forOASIS
            use_llm: Whether to useLLMGenerate detailed persona

        Returns:
            OasisAgentProfile
        """
        entity_type = entity.get_entity_type() or "Entity"

        # Basic information
        name = entity.name
        user_name = self._generate_username(name)

        # Build contextual information
        context = self._build_entity_context(entity)

        if use_llm:
            # useLLMGenerate detailed persona
            profile_data = self._generate_profile_with_llm(
                entity_name=name,
                entity_type=entity_type,
                entity_summary=entity.summary,
                entity_attributes=entity.attributes,
                context=context,
            )
        else:
            # Use rules to generate basic characters
            profile_data = self._generate_profile_rule_based(
                entity_name=name,
                entity_type=entity_type,
                entity_summary=entity.summary,
                entity_attributes=entity.attributes,
            )

        return OasisAgentProfile(
            user_id=user_id,
            user_name=user_name,
            name=name,
            bio=profile_data.get("bio", f"{entity_type}: {name}"),
            persona=profile_data.get(
                "persona", entity.summary or f"A {entity_type} named {name}."
            ),
            karma=profile_data.get("karma", random.randint(500, 5000)),
            friend_count=profile_data.get("friend_count", random.randint(50, 500)),
            follower_count=profile_data.get(
                "follower_count", random.randint(100, 1000)
            ),
            statuses_count=profile_data.get(
                "statuses_count", random.randint(100, 2000)
            ),
            age=profile_data.get("age"),
            gender=profile_data.get("gender"),
            mbti=profile_data.get("mbti"),
            country=profile_data.get("country"),
            profession=profile_data.get("profession"),
            interested_topics=profile_data.get("interested_topics", []),
            source_entity_uuid=entity.uuid,
            source_entity_type=entity_type,
        )

    def _generate_username(self, name: str) -> str:
        """Generate username"""
        # Remove special characters and convert to lowercase
        username = name.lower().replace(" ", "_")
        username = "".join(c for c in username if c.isalnum() or c == "_")

        # Add random suffix to avoid duplication

        suffix = secrets.token_hex(2)
        return f"{username}_{suffix}"

    def _search_zep_for_entity(self, entity: EntityNode) -> Dict[str, Any]:
        """
        useZepGraph hybrid search function obtains rich information related to entities

        ZepThere is no built-in hybrid search interface, you need to search separatelyedgesandnodesThen merge the results.
        Search simultaneously using parallel requests to improve efficiency.

        Args:
            entity: entity node object

        Returns:
            Includefacts, node_summaries, contextdictionary
        """

        if not self.zep_client:
            return {"facts": [], "node_summaries": [], "context": ""}

        entity_name = entity.name

        results = {"facts": [], "node_summaries": [], "context": ""}

        # Must havegraph_idto search
        if not self.graph_id:
            logger.debug("jump overZepRetrieval: not setgraph_id")
            return results

        comprehensive_query = f"about{entity_name}All information, activities, events, relationships and context of"

        def search_edges():
            """search edge(fact/relation)- With retry mechanism"""
            max_retries = 3
            delay = 2.0

            for attempt in range(max_retries):
                try:
                    return self.zep_client.graph.search(
                        query=comprehensive_query,
                        graph_id=self.graph_id,
                        limit=30,
                        scope="edges",
                        reranker="rrf",
                    )
                except Exception as e:
                    if attempt < max_retries - 1:
                        logger.debug(
                            f"ZepEdge search {attempt + 1} failed: {str(e)[:80]}, Retrying..."
                        )
                        time.sleep(delay)
                        delay *= 2
                    else:
                        logger.debug(
                            f"ZepSearch at {max_retries} Still failed after attempts: {e}"
                        )
            return None

        def search_nodes():
            """Search Node (Entity Summary)- With retry mechanism"""
            max_retries = 3
            delay = 2.0

            for attempt in range(max_retries):
                try:
                    return self.zep_client.graph.search(
                        query=comprehensive_query,
                        graph_id=self.graph_id,
                        limit=20,
                        scope="nodes",
                        reranker="rrf",
                    )
                except Exception as e:
                    if attempt < max_retries - 1:
                        logger.debug(
                            f"ZepNode search No. {attempt + 1} failed: {str(e)[:80]}, Retrying..."
                        )
                        time.sleep(delay)
                        delay *= 2
                    else:
                        logger.debug(
                            f"ZepNode search in {max_retries} Still failed after attempts: {e}"
                        )
            return None

        try:
            # Parallel executionedgesandnodessearch
            with ThreadPoolExecutor(max_workers=2) as executor:
                edge_future = executor.submit(search_edges)
                node_future = executor.submit(search_nodes)

                # Get results
                edge_result = edge_future.result(timeout=30)
                node_result = node_future.result(timeout=30)

            # Processing edge search results
            all_facts = set()
            if edge_result and hasattr(edge_result, "edges") and edge_result.edges:
                for edge in edge_result.edges:
                    if hasattr(edge, "fact") and edge.fact:
                        all_facts.add(edge.fact)
            results["facts"] = list(all_facts)

            # Process node search results
            all_summaries = set()
            if node_result and hasattr(node_result, "nodes") and node_result.nodes:
                for node in node_result.nodes:
                    if hasattr(node, "summary") and node.summary:
                        all_summaries.add(node.summary)
                    if hasattr(node, "name") and node.name and node.name != entity_name:
                        all_summaries.add(f"related entities: {node.name}")
            results["node_summaries"] = list(all_summaries)

            # Build comprehensive context
            context_parts = []
            if results["facts"]:
                context_parts.append(
                    "factual information:\n"
                    + "\n".join(f"- {f}" for f in results["facts"][:20])
                )
            if results["node_summaries"]:
                context_parts.append(
                    "related entities:\n"
                    + "\n".join(f"- {s}" for s in results["node_summaries"][:10])
                )
            results["context"] = "\n\n".join(context_parts)

            logger.info(
                f"ZepMixed search completed: {entity_name}, get {len(results['facts'])} facts, {len(results['node_summaries'])} related nodes"
            )

        except TimeoutError:
            logger.warning(f"ZepRetrieval timeout ({entity_name})")
        except Exception as e:
            logger.warning(f"ZepRetrieval failed ({entity_name}): {e}")

        return results

    def _build_entity_context(self, entity: EntityNode) -> str:
        """
        Build complete contextual information for an entity

        include:
        1. Side information (facts) about the entity itself
        2. Details of the associated node
        3. ZepMix the rich information retrieved
        """
        context_parts = []

        # 1. Add entity attribute information
        if entity.attributes:
            attrs = []
            for key, value in entity.attributes.items():
                if value and str(value).strip():
                    attrs.append(f"- {key}: {value}")
            if attrs:
                context_parts.append("### Entity properties\n" + "\n".join(attrs))

        # 2. Add relevant side information (facts/relation)
        existing_facts = set()
        if entity.related_edges:
            relationships = []
            for edge in entity.related_edges:  # No limit on quantity
                fact = edge.get("fact", "")
                edge_name = edge.get("edge_name", "")
                direction = edge.get("direction", "")

                if fact:
                    relationships.append(f"- {fact}")
                    existing_facts.add(fact)
                elif edge_name:
                    if direction == "outgoing":
                        relationships.append(
                            f"- {entity.name} --[{edge_name}]--> (related entities)"
                        )
                    else:
                        relationships.append(
                            f"- (related entities) --[{edge_name}]--> {entity.name}"
                        )

            if relationships:
                context_parts.append(
                    "### Relevant facts and relationships\n" + "\n".join(relationships)
                )

        # 3. Add details about associated nodes
        if entity.related_nodes:
            related_info = []
            for node in entity.related_nodes:  # No limit on quantity
                node_name = node.get("name", "")
                node_labels = node.get("labels", [])
                node_summary = node.get("summary", "")

                # Filter out default tags
                custom_labels = [
                    lbl for lbl in node_labels if lbl not in ["Entity", "Node"]
                ]
                label_str = f" ({', '.join(custom_labels)})" if custom_labels else ""

                if node_summary:
                    related_info.append(f"- **{node_name}**{label_str}: {node_summary}")
                else:
                    related_info.append(f"- **{node_name}**{label_str}")

            if related_info:
                context_parts.append(
                    "### Related entity information\n" + "\n".join(related_info)
                )

        # 4. useZepHybrid search for richer information
        zep_results = self._search_zep_for_entity(entity)

        if zep_results.get("facts"):
            # Deduplication: exclude existing facts
            new_facts = [f for f in zep_results["facts"] if f not in existing_facts]
            if new_facts:
                context_parts.append(
                    "### ZepFactual information retrieved\n"
                    + "\n".join(f"- {f}" for f in new_facts[:15])
                )

        if zep_results.get("node_summaries"):
            context_parts.append(
                "### ZepRetrieved related nodes\n"
                + "\n".join(f"- {s}" for s in zep_results["node_summaries"][:10])
            )

        return "\n\n".join(context_parts)

    def _is_individual_entity(self, entity_type: str) -> bool:
        """Determine whether it is a personal type entity"""
        return entity_type.lower() in self.INDIVIDUAL_ENTITY_TYPES

    def _is_group_entity(self, entity_type: str) -> bool:
        """Determine whether it is a group/Organization type entity"""
        return entity_type.lower() in self.GROUP_ENTITY_TYPES

    def _generate_profile_with_llm(
        self,
        entity_name: str,
        entity_type: str,
        entity_summary: str,
        entity_attributes: Dict[str, Any],
        context: str,
    ) -> Dict[str, Any]:
        """
        useLLMGenerate highly detailed personas

        Distinguish based on entity type:
        - Personal entity: generate specific character settings
        - group/Organizational entities: Generate representative account settings
        """

        is_individual = self._is_individual_entity(entity_type)

        if is_individual:
            prompt = self._build_individual_persona_prompt(
                entity_name, entity_type, entity_summary, entity_attributes, context
            )
        else:
            prompt = self._build_group_persona_prompt(
                entity_name, entity_type, entity_summary, entity_attributes, context
            )

        # Try multiple builds until successful or maximum retries reached
        max_attempts = 3
        last_error = None

        for attempt in range(max_attempts):
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": self._get_system_prompt(is_individual),
                        },
                        {"role": "user", "content": prompt},
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7
                    - (attempt * 0.1),  # Lower the temperature each time you retry
                    # Not setmax_tokens,letLLMfree play
                )

                content = response.choices[0].message.content

                # Check if truncated (finish_reasonno'stop'
                finish_reason = response.choices[0].finish_reason
                if finish_reason == "length":
                    logger.warning(
                        f"LLMOutput is truncated (attempt {attempt + 1}), try to fix..."
                    )
                    content = self._fix_truncated_json(content)

                # try to parseJSON
                try:
                    result = json.loads(content)

                    # Validate required fields
                    if "bio" not in result or not result["bio"]:
                        result["bio"] = (
                            entity_summary[:200]
                            if entity_summary
                            else f"{entity_type}: {entity_name}"
                        )
                    if "persona" not in result or not result["persona"]:
                        result["persona"] = (
                            entity_summary or f"{entity_name}is a{entity_type}"
                        )

                    return result

                except json.JSONDecodeError as je:
                    logger.warning(
                        f"JSONParsing failed (attempt {attempt + 1}): {str(je)[:80]}"
                    )

                    # try to fixJSON
                    result = self._try_fix_json(
                        content, entity_name, entity_type, entity_summary
                    )
                    if result.get("_fixed"):
                        del result["_fixed"]
                        return result

                    last_error = je

            except Exception as e:
                logger.warning(f"LLMcall failed (attempt {attempt + 1}): {str(e)[:80]}")
                last_error = e
                time.sleep(1 * (attempt + 1))  # Exponential save

        logger.warning(
            f"LLMFailed to generate character ({max_attempts}attempts): {last_error}, Generate using rules"
        )
        return self._generate_profile_rule_based(
            entity_name, entity_type, entity_summary, entity_attributes
        )

    def _fix_truncated_json(self, content: str) -> str:
        """fix truncatedJSON(The output ismax_tokenslimit truncation)"""

        # ifJSONis truncated, try to close it
        content = content.strip()

        # Count unclosed parentheses
        open_braces = content.count("{") - content.count("}")
        open_brackets = content.count("[") - content.count("]")

        # Check if there is an unclosed string
        # Simple check: If there is no comma or closing bracket after the last quote, the string may be truncated
        if content and content[-1] not in '",}]':
            # Try to close the string
            content += '"'

        # closing bracket
        content += "]" * open_brackets
        content += "}" * open_braces

        return content

    def _try_fix_json(
        self, content: str, entity_name: str, entity_type: str, entity_summary: str = ""
    ) -> Dict[str, Any]:
        """Try to repair the brokenJSON"""

        # 1. First try to fix the truncated case
        content = self._fix_truncated_json(content)

        # 2. Try to extractJSONpart
        json_match = re.search(r"\{[\s\S]*\}", content)
        if json_match:
            json_str = json_match.group()

            # 3. Dealing with newline characters in strings
            # Find all string values ​​and replace newlines in them
            def fix_string_newlines(match):
                s = match.group(0)
                # Replace actual newlines within a string with spaces
                s = s.replace("\n", " ").replace("\r", " ")
                # Replace extra spaces
                s = re.sub(r"\s+", " ", s)
                return s

            # matchJSONstring value
            json_str = re.sub(
                r'"[^"\\]*(?:\\.[^"\\]*)*"', fix_string_newlines, json_str
            )

            # 4. try to parse
            try:
                result = json.loads(json_str)
                result["_fixed"] = True
                return result
            except json.JSONDecodeError:
                # 5. If it still fails, try a more radical fix
                try:
                    # Remove all control characters
                    json_str = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", json_str)
                    # Replace all consecutive whitespace
                    json_str = re.sub(r"\s+", " ", json_str)
                    result = json.loads(json_str)
                    result["_fixed"] = True
                    return result
                except Exception:
                    pass

        # 6. Try to extract some information from the content
        bio_match = re.search(r'"bio"\s*:\s*"([^"]*)"', content)
        persona_match = re.search(
            r'"persona"\s*:\s*"([^"]*)', content
        )  # may be truncated

        bio = (
            bio_match.group(1)
            if bio_match
            else (
                entity_summary[:200]
                if entity_summary
                else f"{entity_type}: {entity_name}"
            )
        )
        persona = (
            persona_match.group(1)
            if persona_match
            else (entity_summary or f"{entity_name}is a{entity_type}")
        )

        # If meaningful content is extracted, mark it as fixed
        if bio_match or persona_match:
            logger.info("from damagedJSONSome information was extracted from")
            return {"bio": bio, "persona": persona, "_fixed": True}

        # 7. Complete failure, return to infrastructure
        logger.warning("JSONRepair failed, return to infrastructure")
        return {
            "bio": entity_summary[:200]
            if entity_summary
            else f"{entity_type}: {entity_name}",
            "persona": entity_summary or f"{entity_name}is a{entity_type}",
        }

    def _get_system_prompt(self, is_individual: bool) -> str:
        """Get system prompt words"""
        base_prompt = "You are an expert in social media persona generation. Generate detailed and realistic personas for public opinion simulation,Restore the existing reality to the greatest extent possible. Must return a validJSONformat, all string values ​​must not contain unescaped newlines. Use Western."
        return base_prompt

    def _build_individual_persona_prompt(
        self,
        entity_name: str,
        entity_type: str,
        entity_summary: str,
        entity_attributes: Dict[str, Any],
        context: str,
    ) -> str:
        """Construct detailed personality prompts for personal entities"""

        attrs_str = (
            json.dumps(entity_attributes, ensure_ascii=False)
            if entity_attributes
            else "none"
        )
        context_str = context[:3000] if context else "no additional context"

        return f"""Generate detailed social media personas for entities,Restore the existing reality to the greatest extent possible.

Entity name: {entity_name}
Entity type: {entity_type}
Entity summary: {entity_summary}
Entity properties: {attrs_str}

contextual information:
{context_str}

Please generateJSON, containing the following fields:

1. bio: social media introduction,200Character
2. persona: Detailed character description (2000the plain text of the word), which needs to include:
   - Basic information (age, occupation, educational background, location)
   - Character background (important experiences, connections to events, social relationships)
   - Character Traits (MBTIType, core personality, emotional expression)
   - Social media behavior (posting frequency, content preferences, interaction style, language characteristics)
   - Point of view (attitude towards the topic, possible irritation)/touching content)
   - Unique characteristics (mantra, special experiences, personal hobbies)
   - Personal memory (an important part of the personality, it should introduce the relationship between the individual and the event, as well as the individual's actions and reactions in the event)
3. age: Age number (must be an integer)
4. gender: Gender, must be in English: "male" or "female"
5. mbti: MBTIType (such asINTJENFPwait)
6. country: Country (use Western, e.g."USA"
7. profession: Profession
8. interested_topics: array of interesting topics

important:
- All field values ​​must be strings or numbers, do not use newlines
- personaMust be a coherent text description
- Use Western (exceptgenderFields must be in Englishmale/female
- Content should be consistent with entity information
- ageMust be a valid integer,gendermust be"male"or"female"
"""

    def _build_group_persona_prompt(
        self,
        entity_name: str,
        entity_type: str,
        entity_summary: str,
        entity_attributes: Dict[str, Any],
        context: str,
    ) -> str:
        """Build a group/Detailed personal prompts for institutional entities"""

        attrs_str = (
            json.dumps(entity_attributes, ensure_ascii=False)
            if entity_attributes
            else "none"
        )
        context_str = context[:3000] if context else "no additional context"

        return f"""for institutions/Group entities generate detailed social media account settings,Restore the existing reality to the greatest extent possible.

Entity name: {entity_name}
Entity type: {entity_type}
Entity summary: {entity_summary}
Entity properties: {attrs_str}

contextual information:
{context_str}

Please generateJSON, containing the following fields:

1. bio: Official account introduction,200Words, professional and decent
2. persona: Detailed account setting description (2000the plain text of the word), which needs to include:
   - Basic information of the organization (formal name, nature of the organization, background of establishment, main functions)
   - Account positioning (account type, target audience, core functions)
   - Speech style (language characteristics, common expressions, taboo topics)
   - Publish content characteristics (content type, publishing frequency, active time period)
   - Position and attitude (official position on core topics, handling of disputes)
   - Special instructions (representative group portrait, operating habits)
   - Institutional memory (an important part of the institution's personality, which should introduce the relationship between the institution and the event, as well as the institution's actions and reactions in the event)
3. age: Fixed filling30(Virtual age of institutional account)
4. gender: Fixed filling"other"(Institutional account useothermeans impersonal)
5. mbti: MBTIType, used to describe the account style, such asISTJRepresents strictness and conservatism
6. country: Country (use Western, e.g."USA"
7. profession: Organizational Function Description
8. interested_topics: array of areas of concern

important:
- All field values ​​must be strings or numbers, not allowednullvalue
- personaIt must be a coherent text description, do not use line breaks
- Use Western (exceptgenderFields must be in English"other"
- ageMust be an integer30genderMust be a string"other"
- Speeches from institutional accounts must conform to their identity and positioning"""

    def _generate_profile_rule_based(
        self,
        entity_name: str,
        entity_type: str,
        entity_summary: str,
        entity_attributes: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Use rules to generate basic characters"""

        # Generate different personas based on entity types
        entity_type_lower = entity_type.lower()

        if entity_type_lower in ["student", "alumni"]:
            return {
                "bio": f"{entity_type} with interests in academics and social issues.",
                "persona": f"{entity_name} is a {entity_type.lower()} who is actively engaged in academic and social discussions. They enjoy sharing perspectives and connecting with peers.",
                "age": random.randint(18, 30),
                "gender": random.choice(["male", "female"]),
                "mbti": random.choice(self.MBTI_TYPES),
                "country": random.choice(self.COUNTRIES),
                "profession": "Student",
                "interested_topics": ["Education", "Social Issues", "Technology"],
            }

        elif entity_type_lower in ["publicfigure", "expert", "faculty"]:
            return {
                "bio": "Expert and thought leader in their field.",
                "persona": f"{entity_name} is a recognized {entity_type.lower()} who shares insights and opinions on important matters. They are known for their expertise and influence in public discourse.",
                "age": random.randint(35, 60),
                "gender": random.choice(["male", "female"]),
                "mbti": random.choice(["ENTJ", "INTJ", "ENTP", "INTP"]),
                "country": random.choice(self.COUNTRIES),
                "profession": entity_attributes.get("occupation", "Expert"),
                "interested_topics": ["Politics", "Economics", "Culture & Society"],
            }

        elif entity_type_lower in ["mediaoutlet", "socialmediaplatform"]:
            return {
                "bio": f"Official account for {entity_name}. News and updates.",
                "persona": f"{entity_name} is a media entity that reports news and facilitates public discourse. The account shares timely updates and engages with the audience on current events.",
                "age": 30,  # Institutional virtual age
                "gender": "other",  # Institutional useother
                "mbti": "ISTJ",  # Institutional style: Rigorous and conservative
                "country": "USA",
                "profession": "Media",
                "interested_topics": [
                    "General News",
                    "Current Events",
                    "Public Affairs",
                ],
            }

        elif entity_type_lower in [
            "university",
            "governmentagency",
            "ngo",
            "organization",
        ]:
            return {
                "bio": f"Official account of {entity_name}.",
                "persona": f"{entity_name} is an institutional entity that communicates official positions, announcements, and engages with stakeholders on relevant matters.",
                "age": 30,  # Institutional virtual age
                "gender": "other",  # Institutional useother
                "mbti": "ISTJ",  # Institutional style: Rigorous and conservative
                "country": "USA",
                "profession": entity_type,
                "interested_topics": [
                    "Public Policy",
                    "Community",
                    "Official Announcements",
                ],
            }

        else:
            # Default persona
            return {
                "bio": entity_summary[:150]
                if entity_summary
                else f"{entity_type}: {entity_name}",
                "persona": entity_summary
                or f"{entity_name} is a {entity_type.lower()} participating in social discussions.",
                "age": random.randint(25, 50),
                "gender": random.choice(["male", "female"]),
                "mbti": random.choice(self.MBTI_TYPES),
                "country": random.choice(self.COUNTRIES),
                "profession": entity_type,
                "interested_topics": ["General", "Social Issues"],
            }

    def set_graph_id(self, graph_id: str):
        """Set up the mapIDused forZepSearch"""
        self.graph_id = graph_id

    def generate_profiles_from_entities(
        self,
        entities: List[EntityNode],
        use_llm: bool = True,
        progress_callback: Optional[callable] = None,
        graph_id: Optional[str] = None,
        parallel_count: int = 5,
        realtime_output_path: Optional[str] = None,
        output_platform: str = "reddit",
    ) -> List[OasisAgentProfile]:
        """
        Generate from entities in batchesAgent Profile(Supports parallel generation)

        Args:
            entities: Entity list
            use_llm: Whether to useLLMGenerate detailed persona
            progress_callback: Progress callback function (current, total, message)
            graph_id: AtlasID, used forZepSearch for richer context
            parallel_count: Number of parallel builds, default5
            realtime_output_path: File path to be written to in real time (if provided, written once per generation)
            output_platform: Output platform format ("reddit" or "twitter")

        Returns:
            Agent Profilelist
        """

        # set upgraph_idused forZepSearch
        if graph_id:
            self.graph_id = graph_id

        total = len(entities)
        profiles = [None] * total  # Pre-allocated list maintains order
        completed_count = [0]  # Use lists for modification in closures
        lock = Lock()

        # Auxiliary function for writing files in real time
        def save_profiles_realtime():
            """Save the generated profiles to file"""
            if not realtime_output_path:
                return

            with lock:
                # Filter out generated profiles
                existing_profiles = [p for p in profiles if p is not None]
                if not existing_profiles:
                    return

                try:
                    if output_platform == "reddit":
                        # Reddit JSON Format
                        profiles_data = [
                            p.to_reddit_format() for p in existing_profiles
                        ]
                        with open(realtime_output_path, "w", encoding="utf-8") as f:
                            json.dump(profiles_data, f, ensure_ascii=False, indent=2)
                    else:
                        # Twitter CSV Format
                        profiles_data = [
                            p.to_twitter_format() for p in existing_profiles
                        ]
                        if profiles_data:
                            fieldnames = list(profiles_data[0].keys())
                            with open(
                                realtime_output_path, "w", encoding="utf-8", newline=""
                            ) as f:
                                writer = csv.DictWriter(f, fieldnames=fieldnames)
                                writer.writeheader = lambda: writer.writerow(
                                    {k: sanitize_csv_field(k) for k in fieldnames}
                                )
                                writer.writeheader()
                                # Sanitize all fields before writing rows
                                sanitized_profiles_data = [
                                    {
                                        k: sanitize_csv_field(str(v))
                                        for k, v in profile.items()
                                    }
                                    for profile in profiles_data
                                ]
                                writer.writerows(sanitized_profiles_data)
                except Exception as e:
                    logger.warning(f"Save in real time profiles fail: {e}")

        def generate_single_profile(idx: int, entity: EntityNode) -> tuple:
            """Generate a singleprofileworking function"""
            entity_type = entity.get_entity_type() or "Entity"

            try:
                profile = self.generate_profile_from_entity(
                    entity=entity, user_id=result_idx, use_llm=use_llm
                )

                # Real-time output of the generated personality to the console and logs
                self._print_generated_profile(entity.name, entity_type, profile)

                return idx, profile, None

            except Exception as e:
                logger.error(
                    f"Generate entity {entity.name} The persona failed: {str(e)}"
                )
                # create a baseprofile
                fallback_profile = OasisAgentProfile(
                    user_id=result_idx,
                    user_name=self._generate_username(entity.name),
                    name=entity.name,
                    bio=f"{entity_type}: {entity.name}",
                    persona=entity.summary or "A participant in social discussions.",
                    source_entity_uuid=entity.uuid,
                    source_entity_type=entity_type,
                )
                return idx, fallback_profile, str(e)

        logger.info(
            f"Start parallel build {total} indivualAgentPersona (parallel number: {parallel_count}..."
        )
        print(f"\n{'=' * 60}")
        print(
            f"Start generatingAgentPersonality - common {total} entities, number of parallels: {parallel_count}"
        )
        print(f"{'=' * 60}\n")

        # Parallel execution using thread pool
        with ThreadPoolExecutor(max_workers=parallel_count) as executor:
            # Submit all tasks and collect results using map to maintain order
            for result_idx, profile, error in executor.map(
                lambda arg: generate_single_profile(*arg), enumerate(entities)
            ):
                entity = entities[result_idx]
                entity_type = entity.get_entity_type() or "Entity"

                try:
                    profiles[result_idx] = profile

                    with lock:
                        completed_count[0] += 1
                        current = completed_count[0]

                    # Write files in real time
                    save_profiles_realtime()

                    if progress_callback:
                        progress_callback(
                            current,
                            total,
                            f"Completed {current}/{total}: {entity.name}{entity_type}",
                        )

                    if error:
                        logger.warning(
                            f"[{current}/{total}] {entity.name} Use alternate persona: {error}"
                        )
                    else:
                        logger.info(
                            f"[{current}/{total}] Successfully generated character: {entity.name} ({entity_type})"
                        )

                except Exception as e:
                    logger.error(
                        f"Handle entities {entity.name} Exception occurs when: {str(e)}"
                    )
                    with lock:
                        completed_count[0] += 1
                    profiles[result_idx] = OasisAgentProfile(
                        user_id=result_idx,
                        user_name=self._generate_username(entity.name),
                        name=entity.name,
                        bio=f"{entity_type}: {entity.name}",
                        persona=entity.summary
                        or "A participant in social discussions.",
                        source_entity_uuid=entity.uuid,
                        source_entity_type=entity_type,
                    )
                    # Write files in real time (even with alternate avatars)
                    save_profiles_realtime()

        print(f"\n{'=' * 60}")
        print(
            f"The character generation is completed! symbiosis {len([p for p in profiles if p])} indivualAgent"
        )
        print(f"{'=' * 60}\n")

        return profiles

    def _print_generated_profile(
        self, entity_name: str, entity_type: str, profile: OasisAgentProfile
    ):
        """Output the generated personality to the console in real time (complete content, not truncated)"""
        separator = "-" * 70

        # Construct the complete output content (without truncation)
        topics_str = (
            ", ".join(profile.interested_topics)
            if profile.interested_topics
            else "none"
        )

        output_lines = [
            f"\n{separator}",
            f"[Generated] {entity_name} ({entity_type})",
            f"{separator}",
            f"username: {profile.user_name}",
            "",
            "【Introduction】",
            f"{profile.bio}",
            "",
            "[Detailed character design]",
            f"{profile.persona}",
            "",
            "[Basic attributes]",
            f"age: {profile.age} | gender: {profile.gender} | MBTI: {profile.mbti}",
            f"Profession: {profile.profession} | nation: {profile.country}",
            f"Interesting topics: {topics_str}",
            separator,
        ]

        output = "\n".join(output_lines)

        # Just output to the console (to avoid duplication,loggerNo longer output the complete content)
        print(output)

    def save_profiles(
        self,
        profiles: List[OasisAgentProfile],
        file_path: str,
        platform: str = "reddit",
    ):
        """
        keepProfileto file (choose the correct format according to the platform)

        OASISPlatform format requirements:
        - Twitter: CSVFormat
        - Reddit: JSONFormat

        Args:
            profiles: Profilelist
            file_path: file path
            platform: platform type ("reddit" or "twitter")
        """
        if platform == "twitter":
            self._save_twitter_csv(profiles, file_path)
        else:
            self._save_reddit_json(profiles, file_path)

    def _save_twitter_csv(self, profiles: List[OasisAgentProfile], file_path: str):
        """
        keepTwitter ProfileforCSVformat (conforms toOASISofficial requirements)

        OASIS TwitterrequiredCSVFields:
        - user_id: userID(according toCSVorder from0start)
        - name: User real name
        - username: Username in the system
        - user_char: Detailed character description (injected intoLLMSystem prompts, guidanceAgentBehavior)
        - description: A short public profile (displayed on user profile page)

        user_char vs description the difference:
        - user_char: for internal use,LLMSystem prompts, decideAgenthow to think and act
        - description: External display, profile visible to other users
        """

        # Make sure the file extension is.csv
        if not file_path.endswith(".csv"):
            file_path = file_path.replace(".json", ".csv")

        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # writeOASISrequired header
            headers = ["user_id", "name", "username", "user_char", "description"]
            writer.writerow([sanitize_csv_field(h) for h in headers])

            # Write data row
            for idx, profile in enumerate(profiles):
                # user_char: Complete character (bio + persona), used forLLMSystem prompt
                user_char = profile.bio
                if profile.persona and profile.persona != profile.bio:
                    user_char = f"{profile.bio} {profile.persona}"
                # Handle newline characters (CSVReplace with spaces)
                user_char = user_char.replace("\n", " ").replace("\r", " ")

                # description: Short introduction, for external display
                description = profile.bio.replace("\n", " ").replace("\r", " ")

                row = [
                    idx,  # user_id: from0starting orderID
                    profile.name,  # name: real name
                    profile.user_name,  # username: username
                    user_char,  # user_char: Complete character design (internalLLMuse)
                    description,  # description: Short introduction (displayed externally)
                ]
                writer.writerow([sanitize_csv_field(val) for val in row])

        logger.info(
            f"saved {len(profiles)} indivualTwitter Profilearrive {file_path} (OASIS CSVFormat)"
        )

    def _normalize_gender(self, gender: Optional[str]) -> str:
        """
        standardizationgenderThe fields areOASISRequired English format

        OASISRequire: male, female, other
        """
        if not gender:
            return "other"

        gender_lower = gender.lower().strip()

        # Western mapping
        gender_map = {
            "male": "male",
            "female": "female",
            "mechanism": "other",
            "other": "other",
            # Already available in English
        }

        return gender_map.get(gender_lower, "other")

    def _save_reddit_json(self, profiles: List[OasisAgentProfile], file_path: str):
        """
        keepReddit ProfileforJSONFormat

        Use with to_reddit_format() Consistent format, ensuring OASIS can be read correctly.
        must contain user_id field, which is OASIS agent_graph.get_agent() The key to matching!

        Required fields:
        - user_id: userID(integer, used to match initial_posts in poster_agent_id
        - username: username
        - name: display name
        - bio: Introduction
        - persona: Detailed character design
        - age: Age (integer)
        - gender: "male", "female", or "other"
        - mbti: MBTItype
        - country: nation
        """
        data = []
        for idx, profile in enumerate(profiles):
            # Use with to_reddit_format() consistent format
            item = {
                "user_id": profile.user_id
                if profile.user_id is not None
                else idx,  # Key: Must contain user_id
                "username": profile.user_name,
                "name": profile.name,
                "bio": profile.bio[:150] if profile.bio else f"{profile.name}",
                "persona": profile.persona
                or f"{profile.name} is a participant in social discussions.",
                "karma": profile.karma if profile.karma else 1000,
                "created_at": profile.created_at,
                # OASISRequired fields - Make sure there are default values
                "age": profile.age if profile.age else 30,
                "gender": self._normalize_gender(profile.gender),
                "mbti": profile.mbti if profile.mbti else "ISTJ",
                "country": profile.country if profile.country else "USA",
            }

            # optional fields
            if profile.profession:
                item["profession"] = profile.profession
            if profile.interested_topics:
                item["interested_topics"] = profile.interested_topics

            data.append(item)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logger.info(
            f"saved {len(profiles)} indivualReddit Profilearrive {file_path} (JSONformat, includinguser_idField)"
        )

    # Keep old method names as aliases to maintain backward compatibility
    def save_profiles_to_json(
        self,
        profiles: List[OasisAgentProfile],
        file_path: str,
        platform: str = "reddit",
    ):
        """[Deprecated] Please use save_profiles() method"""
        logger.warning("save_profiles_to_jsonDeprecated, please usesave_profilesmethod")
        self.save_profiles(profiles, file_path, platform)
