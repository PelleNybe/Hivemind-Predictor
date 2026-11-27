# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""
Simulation configuration smart generator
useLLMAutomatically generate detailed simulation parameters based on simulation requirements, document content, and map information
Realize full automation, no need to manually set parameters

Adopt a step-by-step generation strategy to avoid failure caused by generating too long content at once:
1. Build time configuration
2. Generate event configuration
3. Batch generationAgentConfiguration
4. Generate platform configuration
"""

import json  # noqa: E402
import math  # noqa: E402
from typing import Dict, Any, List, Optional, Callable  # noqa: E402
from dataclasses import dataclass, field, asdict  # noqa: E402
from datetime import datetime  # noqa: E402

from openai import OpenAI  # noqa: E402

from ..config import Config, AVAILABLE_LLMS  # noqa: E402
from ..utils.logger import get_logger  # noqa: E402
from .zep_entity_reader import EntityNode  # noqa: E402
import time
import re


logger = get_logger("hivemind.simulation_config")

# USA work and rest time configuration (New York time)
CHINA_TIMEZONE_CONFIG = {
    # Late night hours (almost no activity)
    "dead_hours": [0, 1, 2, 3, 4, 5],
    # Morning period (gradual waking up)
    "morning_hours": [6, 7, 8],
    # working hours
    "work_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
    # Evening peak (most active)
    "peak_hours": [19, 20, 21, 22],
    # Night time period (decreased activity)
    "night_hours": [23],
    # activity coefficient
    "activity_multipliers": {
        "dead": 0.05,  # Almost no one in the early morning
        "morning": 0.4,  # Become more active in the morning
        "work": 0.7,  # Moderate working hours
        "peak": 1.5,  # evening peak
        "night": 0.5,  # late night drop
    },
}


@dataclass
class AgentActivityConfig:
    """singleAgentactivity configuration"""

    agent_id: int
    entity_uuid: str
    entity_name: str
    entity_type: str

    # Activity configuration (0.0-1.0)
    activity_level: float = 0.5  # Overall activity

    # Speech frequency (expected number of speeches per hour)
    posts_per_hour: float = 1.0
    comments_per_hour: float = 2.0

    # Active time period (24hour clock,0-23
    active_hours: List[int] = field(default_factory=lambda: list(range(8, 23)))

    # Response speed (response delay to hot events, unit: simulation minutes)
    response_delay_min: int = 5
    response_delay_max: int = 60

    # emotional tendencies (-1.0arrive1.0, negative to positive)
    sentiment_bias: float = 0.0

    # Position (attitude towards a specific topic)
    stance: str = "neutral"  # supportive, opposing, neutral, observer

    # Influence weight (determines the influence of other people’s opinions on their speech)Agentprobability of seeing)
    influence_weight: float = 1.0


@dataclass
class TimeSimulationConfig:
    """Time simulation configuration (based on Western people’s work and rest habits)"""

    # Total simulation duration (simulation hours)
    total_simulation_hours: int = 72  # Default simulation72Hour(3sky)

    # Time of reps per round (simulated minutes)- default60minute(1hours), speeding up the flow of time
    minutes_per_round: int = 60

    # activated hourlyAgentQuantity range
    agents_per_hour_min: int = 5
    agents_per_hour_max: int = 20

    # Peak hours (evening19-22point, the time when Western people are most active)
    peak_hours: List[int] = field(default_factory=lambda: [19, 20, 21, 22])
    peak_activity_multiplier: float = 1.5

    # Low time period (early morning0-5point, almost no activity)
    off_peak_hours: List[int] = field(default_factory=lambda: [0, 1, 2, 3, 4, 5])
    off_peak_activity_multiplier: float = 0.05  # Very low activity in the early morning

    # morning session
    morning_hours: List[int] = field(default_factory=lambda: [6, 7, 8])
    morning_activity_multiplier: float = 0.4

    # working hours
    work_hours: List[int] = field(
        default_factory=lambda: [9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
    )
    work_activity_multiplier: float = 0.7


@dataclass
class EventConfig:
    """event configuration"""

    # Initial event (the triggering event when the simulation starts)
    initial_posts: List[Dict[str, Any]] = field(default_factory=list)

    # Timed events (events triggered at a specific time)
    scheduled_events: List[Dict[str, Any]] = field(default_factory=list)

    # hot topic keywords
    hot_topics: List[str] = field(default_factory=list)

    # Public opinion guidance direction
    narrative_direction: str = ""


@dataclass
class PlatformConfig:
    """Platform specific configuration"""

    platform: str  # twitter or reddit

    # Recommended algorithm weight
    recency_weight: float = 0.4  # time freshness
    popularity_weight: float = 0.3  # heat
    relevance_weight: float = 0.3  # Relevance

    # Viral spread threshold (how many interactions are reached before spreading is triggered)
    viral_threshold: int = 10

    # The strength of the echo chamber effect (the extent to which similar opinions gather together)
    echo_chamber_strength: float = 0.5


@dataclass
class SimulationParameters:
    """Complete simulation parameter configuration"""

    # Basic information
    simulation_id: str
    project_id: str
    graph_id: str
    simulation_requirement: str

    # Time configuration
    time_config: TimeSimulationConfig = field(default_factory=TimeSimulationConfig)

    # AgentConfiguration list
    agent_configs: List[AgentActivityConfig] = field(default_factory=list)

    # event configuration
    event_config: EventConfig = field(default_factory=EventConfig)

    # Platform configuration
    twitter_config: Optional[PlatformConfig] = None
    reddit_config: Optional[PlatformConfig] = None

    # LLMConfiguration
    llm_model: str = ""
    llm_base_url: str = ""

    # Generate metadata
    generated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    generation_reasoning: str = ""  # LLMexplanation of reasoning

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        time_dict = asdict(self.time_config)
        return {
            "simulation_id": self.simulation_id,
            "project_id": self.project_id,
            "graph_id": self.graph_id,
            "simulation_requirement": self.simulation_requirement,
            "time_config": time_dict,
            "agent_configs": [asdict(a) for a in self.agent_configs],
            "event_config": asdict(self.event_config),
            "twitter_config": asdict(self.twitter_config)
            if self.twitter_config
            else None,
            "reddit_config": asdict(self.reddit_config) if self.reddit_config else None,
            "llm_model": self.llm_model,
            "llm_base_url": self.llm_base_url,
            "generated_at": self.generated_at,
            "generation_reasoning": self.generation_reasoning,
        }

    def to_json(self, indent: int = 2) -> str:
        """Convert toJSONstring"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


class SimulationConfigGenerator:
    """
    Simulation configuration smart generator

    useLLMAnalyze simulation requirements, document content, and map entity information,
    Automatically generate optimal simulation parameter configurations

    Use a step-by-step generation strategy:
    1. Build time configuration and event configuration (lightweight)
    2. Batch generationAgentConfiguration (per batch10-20indivual)
    3. Generate platform configuration
    """

    # Maximum number of characters in context
    MAX_CONTEXT_LENGTH = 50000
    # generated in each batchAgentquantity
    AGENTS_PER_BATCH = 15

    # Context truncation length for each step (number of characters)
    TIME_CONFIG_CONTEXT_LENGTH = 10000  # Time configuration
    EVENT_CONFIG_CONTEXT_LENGTH = 8000  # event configuration
    ENTITY_SUMMARY_LENGTH = 300  # Entity summary
    AGENT_SUMMARY_LENGTH = 300  # AgentSummary of entities in configuration
    ENTITIES_PER_TYPE_DISPLAY = 20  # Display quantity of each type of entity

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        llm_provider: Optional[str] = None,
    ):
        self.api_key = api_key or Config.LLM_API_KEY
        self.base_url = base_url or Config.LLM_BASE_URL
        self.model_name = model_name or Config.LLM_MODEL_NAME

        self.llm_provider = llm_provider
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

        if not self.api_key and self.llm_provider != "ollama":
            raise ValueError(f"LLM_API_KEY Not configured for {self.llm_provider}")

        if self.llm_provider == "ollama" and not self.api_key:
            self.api_key = "ollama"

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_config(
        self,
        simulation_id: str,
        project_id: str,
        graph_id: str,
        simulation_requirement: str,
        document_text: str,
        entities: List[EntityNode],
        enable_twitter: bool = True,
        enable_reddit: bool = True,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> SimulationParameters:
        """
        Intelligent generation of complete simulation configurations (step-by-step generation)

        Args:
            simulation_id: simulationID
            project_id: projectID
            graph_id: AtlasID
            simulation_requirement: Simulation requirement description
            document_text: Original document content
            entities: Filtered entity list
            enable_twitter: Whether to enableTwitter
            enable_reddit: Whether to enableReddit
            progress_callback: Progress callback function(current_step, total_steps, message)

        Returns:
            SimulationParameters: Complete simulation parameters
        """
        logger.info(
            f"Start intelligently generating simulation configurations: simulation_id={simulation_id}, Number of entities={len(entities)}"
        )

        # Calculate the total number of steps
        num_batches = math.ceil(len(entities) / self.AGENTS_PER_BATCH)
        total_steps = (
            3 + num_batches
        )  # Time configuration + event configuration + NbatchAgent + Platform configuration
        current_step = 0

        def report_progress(step: int, message: str):
            nonlocal current_step
            current_step = step
            if progress_callback:
                progress_callback(step, total_steps, message)
            logger.info(f"[{step}/{total_steps}] {message}")

        # 1. Build basic contextual information
        context = self._build_context(
            simulation_requirement=simulation_requirement,
            document_text=document_text,
            entities=entities,
        )

        reasoning_parts = []

        # ========== step1: Build time configuration ==========
        report_progress(1, "Build time configuration...")
        num_entities = len(entities)
        time_config_result = self._generate_time_config(context, num_entities)
        time_config = self._parse_time_config(time_config_result, num_entities)
        reasoning_parts.append(
            f"Time configuration: {time_config_result.get('reasoning', 'success')}"
        )

        # ========== step2: Generate event configuration ==========
        report_progress(2, "Generate event configurations and hot topics...")
        event_config_result = self._generate_event_config(
            context, simulation_requirement, entities
        )
        event_config = self._parse_event_config(event_config_result)
        reasoning_parts.append(
            f"event configuration: {event_config_result.get('reasoning', 'success')}"
        )

        # ========== step3-N: Batch generationAgentConfiguration ==========
        all_agent_configs = []
        for batch_idx in range(num_batches):
            start_idx = batch_idx * self.AGENTS_PER_BATCH
            end_idx = min(start_idx + self.AGENTS_PER_BATCH, len(entities))
            batch_entities = entities[start_idx:end_idx]

            report_progress(
                3 + batch_idx,
                f"generateAgentConfiguration ({start_idx + 1}-{end_idx}/{len(entities)})...",
            )

            batch_configs = self._generate_agent_configs_batch(
                context=context,
                entities=batch_entities,
                start_idx=start_idx,
                simulation_requirement=simulation_requirement,
            )
            all_agent_configs.extend(batch_configs)

        reasoning_parts.append(
            f"AgentConfiguration: Successfully generated {len(all_agent_configs)} indivual"
        )

        # ========== Assign a publisher to the initial post Agent ==========
        logger.info("Assign the appropriate publisher to the initial post Agent...")
        event_config = self._assign_initial_post_agents(event_config, all_agent_configs)
        assigned_count = len(
            [
                p
                for p in event_config.initial_posts
                if p.get("poster_agent_id") is not None
            ]
        )
        reasoning_parts.append(
            f"Initial post allocation: {assigned_count} posts have assigned publishers"
        )

        # ========== last step: Generate platform configuration ==========
        report_progress(total_steps, "Generate platform configuration...")
        twitter_config = None
        reddit_config = None

        if enable_twitter:
            twitter_config = PlatformConfig(
                platform="twitter",
                recency_weight=0.4,
                popularity_weight=0.3,
                relevance_weight=0.3,
                viral_threshold=10,
                echo_chamber_strength=0.5,
            )

        if enable_reddit:
            reddit_config = PlatformConfig(
                platform="reddit",
                recency_weight=0.3,
                popularity_weight=0.4,
                relevance_weight=0.3,
                viral_threshold=15,
                echo_chamber_strength=0.6,
            )

        # Build final parameters
        params = SimulationParameters(
            simulation_id=simulation_id,
            project_id=project_id,
            graph_id=graph_id,
            simulation_requirement=simulation_requirement,
            time_config=time_config,
            agent_configs=all_agent_configs,
            event_config=event_config,
            twitter_config=twitter_config,
            reddit_config=reddit_config,
            llm_model=self.model_name,
            llm_base_url=self.base_url,
            generation_reasoning=" | ".join(reasoning_parts),
        )

        logger.info(
            f"Simulation configuration generation completed: {len(params.agent_configs)} indivualAgentConfiguration"
        )

        return params

    def _build_context(
        self,
        simulation_requirement: str,
        document_text: str,
        entities: List[EntityNode],
    ) -> str:
        """buildLLMcontext, truncated to maximum length"""

        # Entity summary
        entity_summary = self._summarize_entities(entities)

        # Build context
        context_parts = [
            f"## Simulation requirements\n{simulation_requirement}",
            f"\n## Entity information ({len(entities)}indivual)\n{entity_summary}",
        ]

        current_length = sum(len(p) for p in context_parts)
        remaining_length = (
            self.MAX_CONTEXT_LENGTH - current_length - 500
        )  # Keep500character margin

        if remaining_length > 0 and document_text:
            doc_text = document_text[:remaining_length]
            if len(document_text) > remaining_length:
                doc_text += "\n...(Document truncated)"
            context_parts.append(f"\n## Original document content\n{doc_text}")

        return "\n".join(context_parts)

    def _summarize_entities(self, entities: List[EntityNode]) -> str:
        """Generate entity summary"""
        lines = []

        # Group by type
        by_type: Dict[str, List[EntityNode]] = {}
        for e in entities:
            t = e.get_entity_type() or "Unknown"
            if t not in by_type:
                by_type[t] = []
            by_type[t].append(e)

        for entity_type, type_entities in by_type.items():
            lines.append(f"\n### {entity_type} ({len(type_entities)}indivual)")
            # Use configured display number and summary length
            display_count = self.ENTITIES_PER_TYPE_DISPLAY
            summary_len = self.ENTITY_SUMMARY_LENGTH
            for e in type_entities[:display_count]:
                summary_preview = (
                    (e.summary[:summary_len] + "...")
                    if len(e.summary) > summary_len
                    else e.summary
                )
                lines.append(f"- {e.name}: {summary_preview}")
            if len(type_entities) > display_count:
                lines.append(
                    f"  ... besides {len(type_entities) - display_count} indivual"
                )

        return "\n".join(lines)

    def _call_llm_with_retry(self, prompt: str, system_prompt: str) -> Dict[str, Any]:
        """With retryLLMcall, includeJSONfix logic"""

        max_attempts = 3
        last_error = None

        for attempt in range(max_attempts):
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.7
                    - (attempt * 0.1),  # Lower the temperature each time you retry
                    # Not setmax_tokens,letLLMfree play
                )

                content = response.choices[0].message.content
                finish_reason = response.choices[0].finish_reason

                # Check if truncated
                if finish_reason == "length":
                    logger.warning(f"LLMOutput is truncated (attempt {attempt + 1})")
                    content = self._fix_truncated_json(content)

                # try to parseJSON
                try:
                    return json.loads(content)
                except (json.JSONDecodeError, Exception) as e:
                    logger.warning(
                        f"JSONParsing failed (attempt {attempt + 1}): {str(e)[:80]}"
                    )

                    # try to fixJSON
                    fixed = self._try_fix_config_json(content)
                    if fixed:
                        return fixed

                    last_error = e

            except Exception as e:
                logger.warning(f"LLMcall failed (attempt {attempt + 1}): {str(e)[:80]}")
                last_error = e

                time.sleep(2 * (attempt + 1))

        raise last_error or Exception("LLMcall failed")

    def _fix_truncated_json(self, content: str) -> str:
        """fix truncatedJSON"""
        content = content.strip()
        if not content:
            return content

        # Strip markdown wrapper first

        content = re.sub(r"^```[a-zA-Z]*\s*", "", content)
        content = re.sub(r"```\s*$", "", content)
        content = content.strip()

        start_idx = min(
            [i for i in (content.find("{"), content.find("[")) if i != -1], default=-1
        )

        if start_idx != -1:
            content = content[start_idx:]

        in_string = False
        escape = False
        stack = []

        for char in content:
            if escape:
                escape = False
                continue
            if char == "\\":
                escape = True
                continue
            if char == '"':
                in_string = not in_string
                continue

            if not in_string:
                if char in "{[":
                    stack.append(char)
                elif char == "}":
                    if stack and stack[-1] == "{":
                        stack.pop()
                elif char == "]":
                    if stack and stack[-1] == "[":
                        stack.pop()

        if in_string:
            content += '"'

        content = content.rstrip()

        # Remove trailing comma before we close brackets

        content = re.sub(r",\s*$", "", content)

        if content.endswith(":"):
            content += "null"

        temp_content = content
        temp_stack = list(stack)
        while temp_stack:
            char = temp_stack.pop()
            if char == "{":
                temp_content += "}"
            elif char == "[":
                temp_content += "]"

        try:
            json.loads(temp_content)
            return temp_content
        except json.JSONDecodeError as e:
            if "Expecting ':' delimiter" in str(e):
                content += ":null"
            elif "Expecting value" in str(e) or "Expecting ',' delimiter" in str(e):
                if re.search(r"([:,\[])\s*[a-zA-Z0-9.\-+]+$", content):
                    content = re.sub(
                        r"([:,\[])\s*[a-zA-Z0-9.\-+]+$", r"\1null", content
                    )
                elif content.endswith(","):
                    content = content[:-1]

        # Re-build temp content after possible fix
        temp_content = content
        temp_stack = list(stack)
        while temp_stack:
            char = temp_stack.pop()
            if char == "{":
                temp_content += "}"
            elif char == "[":
                temp_content += "]"

        return temp_content

    def _try_fix_config_json(self, content: str) -> Optional[Dict[str, Any]]:
        """Try to fix configurationJSON"""

        # Fix truncated cases
        content = self._fix_truncated_json(content)

        # extractJSONpart
        json_match = re.search(r"\{[\s\S]*\}|\[[\s\S]*\]", content)
        if json_match:
            json_str = json_match.group()

            # Remove single line and block comments if LLM added them
            json_str = re.sub(r'(?<![:"a-zA-Z0-9])//.*', "", json_str)
            json_str = re.sub(r"/\*[\s\S]*?\*/", "", json_str)

            # Remove newline characters from string
            def fix_string(match):
                s = match.group(0)
                s = s.replace("\n", " ").replace("\r", " ")
                s = re.sub(r"\s+", " ", s)
                return s

            json_str = re.sub(r'"[^"\\]*(?:\\.[^"\\]*)*"', fix_string, json_str)

            try:
                return json.loads(json_str)
            except Exception:
                # Try to remove all control characters

                json_str = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", json_str)
                json_str = re.sub(r"\s+", " ", json_str)

                # Remove trailing commas
                json_str = re.sub(r",\s*([\}\]])", r"\1", json_str)

                try:
                    return json.loads(json_str)
                except Exception:
                    pass

        return None

    def _generate_time_config(self, context: str, num_entities: int) -> Dict[str, Any]:
        """Build time configuration"""
        # Truncate length using configured context
        context_truncated = context[: self.TIME_CONFIG_CONTEXT_LENGTH]

        # Calculate the maximum allowed value (80%ofagentnumber)
        max_agents_allowed = max(1, int(num_entities * 0.9))

        prompt = f"""Based on the following simulation requirements, a time simulation configuration is generated.

{context_truncated}

## Task
Please generate time configurationJSON

### Basic principles (for reference only, need to be flexibly adjusted according to specific events and participating groups):
- The user group is Western and must comply with New York time work and rest habits.
- early morning0-5There is almost no activity at the point (activity coefficient0.05
- Morning6-8Points gradually become active (activity coefficient0.4
- working hours9-18Points are moderately active (activity coefficient0.7
- evening19-22The point is the peak period (activity coefficient1.5
- 23Activity decreases after clicking (activity coefficient0.5
- General rules: low activity in the early morning, gradual increase in the morning, medium during working hours, peak in the evening
- **important**: The following example values ​​are for reference only. You need to adjust the specific time period according to the nature of the event and the characteristics of the participating groups.
  - For example: the student group peak may be21-23points; media active throughout the day; official agencies only during working hours
  - For example, sudden hot topics may lead to discussions late at night.off_peak_hours Can be shortened appropriately

### returnJSONformat (nomarkdown

Example:
{{
    "total_simulation_hours": 72,
    "minutes_per_round": 60,
    "agents_per_hour_min": 5,
    "agents_per_hour_max": 50,
    "peak_hours": [19, 20, 21, 22],
    "off_peak_hours": [0, 1, 2, 3, 4, 5],
    "morning_hours": [6, 7, 8],
    "work_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
    "reasoning": "Time configuration description for this event"
}}

Field description:
- total_simulation_hours (int): The total simulation time,24-168Hours, short for emergencies and long for ongoing topics
- minutes_per_round (int): The duration of each round,30-120minutes, recommended60minute
- agents_per_hour_min (int): Minimum activation per hourAgentNumber (value range: 1-{max_agents_allowed}
- agents_per_hour_max (int): Maximum activations per hourAgentNumber (value range: 1-{max_agents_allowed}
- peak_hours (intarray): Peak hours, adjusted according to event participant groups
- off_peak_hours (intarray): Low times, usually late at night and early morning
- morning_hours (intarray): morning session
- work_hours (intarray): working hours
- reasoning (string): Briefly explain why it is configured this way"""

        system_prompt = "You are a social media simulation expert. Return pureJSONThe format and time configuration must conform to Western people’s work and rest habits."

        try:
            return self._call_llm_with_retry(prompt, system_prompt)
        except Exception as e:
            logger.warning(
                f"Time configurationLLMBuild failed: {e}, Use default configuration"
            )
            return self._get_default_time_config(num_entities)

    def _get_default_time_config(self, num_entities: int) -> Dict[str, Any]:
        """Get the default time configuration (Western schedule)"""
        return {
            "total_simulation_hours": 72,
            "minutes_per_round": 60,  # every round1hours, speed up the flow of time
            "agents_per_hour_min": max(1, num_entities // 15),
            "agents_per_hour_max": max(5, num_entities // 5),
            "peak_hours": [19, 20, 21, 22],
            "off_peak_hours": [0, 1, 2, 3, 4, 5],
            "morning_hours": [6, 7, 8],
            "work_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
            "reasoning": "Use the default Western schedule configuration (each round1Hour)",
        }

    def _parse_time_config(
        self, result: Dict[str, Any], num_entities: int
    ) -> TimeSimulationConfig:
        """Parse the time configuration results and verifyagents_per_hourThe value does not exceed the totalagentnumber"""
        # Get original value
        agents_per_hour_min = result.get(
            "agents_per_hour_min", max(1, num_entities // 15)
        )
        agents_per_hour_max = result.get(
            "agents_per_hour_max", max(5, num_entities // 5)
        )

        # Verify and correct: Make sure not to exceed the totalagentnumber
        if agents_per_hour_min > num_entities:
            logger.warning(
                f"agents_per_hour_min ({agents_per_hour_min}) more than totalAgentnumber ({num_entities}), corrected"
            )
            agents_per_hour_min = max(1, num_entities // 10)

        if agents_per_hour_max > num_entities:
            logger.warning(
                f"agents_per_hour_max ({agents_per_hour_max}) more than totalAgentnumber ({num_entities}), corrected"
            )
            agents_per_hour_max = max(agents_per_hour_min + 1, num_entities // 2)

        # make sure min < max
        if agents_per_hour_min >= agents_per_hour_max:
            agents_per_hour_min = max(1, agents_per_hour_max // 2)
            logger.warning(
                f"agents_per_hour_min >= max, has been corrected to {agents_per_hour_min}"
            )

        return TimeSimulationConfig(
            total_simulation_hours=result.get("total_simulation_hours", 72),
            minutes_per_round=result.get(
                "minutes_per_round", 60
            ),  # Default every round1Hour
            agents_per_hour_min=agents_per_hour_min,
            agents_per_hour_max=agents_per_hour_max,
            peak_hours=result.get("peak_hours", [19, 20, 21, 22]),
            off_peak_hours=result.get("off_peak_hours", [0, 1, 2, 3, 4, 5]),
            off_peak_activity_multiplier=0.05,  # Almost no one in the early morning
            morning_hours=result.get("morning_hours", [6, 7, 8]),
            morning_activity_multiplier=0.4,
            work_hours=result.get("work_hours", list(range(9, 19))),
            work_activity_multiplier=0.7,
            peak_activity_multiplier=1.5,
        )

    def _generate_event_config(
        self, context: str, simulation_requirement: str, entities: List[EntityNode]
    ) -> Dict[str, Any]:
        """Generate event configuration"""

        # List representative entity names for each type
        type_examples = {}
        for e in entities:
            etype = e.get_entity_type() or "Unknown"
            if etype not in type_examples:
                type_examples[etype] = []
            if len(type_examples[etype]) < 3:
                type_examples[etype].append(e.name)

        type_info = "\n".join(
            [f"- {t}: {', '.join(examples)}" for t, examples in type_examples.items()]
        )

        # Truncate length using configured context
        context_truncated = context[: self.EVENT_CONFIG_CONTEXT_LENGTH]

        prompt = f"""Based on the following simulation requirements, generate event configurations.

Simulation requirements: {simulation_requirement}

{context_truncated}

## Available entity types and examples
{type_info}

## Task
Please generate event configurationJSON
- Extract hot topic keywords
- Describe the direction of public opinion development
- Design initial post content,**Each post must specify poster_type(publisher type)**

**important**: poster_type must be from above"Available entity types"so that the initial post can be assigned to the appropriate Agent release.
For example: the official statement should be made by Official/University Type Posted, News by MediaOutlet Posted by Student Views by Student release.

returnJSONformat (nomarkdown
{{
    "hot_topics": ["keywords1", "keywords2", ...],
    "narrative_direction": "<Description of the development direction of public opinion>",
    "initial_posts": [
        {{"content": "Post content", "poster_type": "Entity type (must be selected from available types)"}},
        ...
    ],
    "reasoning": "<Brief description>"
}}"""

        system_prompt = "You are an expert in public opinion analysis. Return pureJSONFormat. Notice poster_type Must match an available entity type exactly."

        try:
            return self._call_llm_with_retry(prompt, system_prompt)
        except Exception as e:
            logger.warning(
                f"event configurationLLMBuild failed: {e}, Use default configuration"
            )
            return {
                "hot_topics": [],
                "narrative_direction": "",
                "initial_posts": [],
                "reasoning": "Use default configuration",
            }

    def _parse_event_config(self, result: Dict[str, Any]) -> EventConfig:
        """Parse event configuration results"""
        return EventConfig(
            initial_posts=result.get("initial_posts", []),
            scheduled_events=[],
            hot_topics=result.get("hot_topics", []),
            narrative_direction=result.get("narrative_direction", ""),
        )

    def _assign_initial_post_agents(
        self, event_config: EventConfig, agent_configs: List[AgentActivityConfig]
    ) -> EventConfig:
        """
        Assign the appropriate publisher to the initial post Agent

        According to each post poster_type Match the most suitable agent_id
        """
        if not event_config.initial_posts:
            return event_config

        # Create by entity type agent index
        agents_by_type: Dict[str, List[AgentActivityConfig]] = {}
        for agent in agent_configs:
            etype = agent.entity_type.lower()
            if etype not in agents_by_type:
                agents_by_type[etype] = []
            agents_by_type[etype].append(agent)

        # type mapping table (processing LLM different formats of possible output)
        type_aliases = {
            "official": ["official", "university", "governmentagency", "government"],
            "university": ["university", "official"],
            "mediaoutlet": ["mediaoutlet", "media"],
            "student": ["student", "person"],
            "professor": ["professor", "expert", "teacher"],
            "alumni": ["alumni", "person"],
            "organization": ["organization", "ngo", "company", "group"],
            "person": ["person", "student", "alumni"],
        }

        # Record the used agent Index to avoid reusing the same agent
        used_indices: Dict[str, int] = {}

        updated_posts = []
        for post in event_config.initial_posts:
            poster_type = post.get("poster_type", "").lower()
            content = post.get("content", "")

            # Try to find a match agent
            matched_agent_id = None

            # 1. direct match
            if poster_type in agents_by_type:
                agents = agents_by_type[poster_type]
                idx = used_indices.get(poster_type, 0) % len(agents)
                matched_agent_id = agents[idx].agent_id
                used_indices[poster_type] = idx + 1
            else:
                # 2. Use alias matching
                for alias_key, aliases in type_aliases.items():
                    if poster_type in aliases or alias_key == poster_type:
                        for alias in aliases:
                            if alias in agents_by_type:
                                agents = agents_by_type[alias]
                                idx = used_indices.get(alias, 0) % len(agents)
                                matched_agent_id = agents[idx].agent_id
                                used_indices[alias] = idx + 1
                                break
                    if matched_agent_id is not None:
                        break

            # 3. If still not found, use the highest impact agent
            if matched_agent_id is None:
                logger.warning(
                    f"type not found '{poster_type}' match Agent, use the most influential Agent"
                )
                if agent_configs:
                    # Sort by influence and choose the one with the highest influence
                    sorted_agents = sorted(
                        agent_configs, key=lambda a: a.influence_weight, reverse=True
                    )
                    matched_agent_id = sorted_agents[0].agent_id
                else:
                    matched_agent_id = 0

            updated_posts.append(
                {
                    "content": content,
                    "poster_type": post.get("poster_type", "Unknown"),
                    "poster_agent_id": matched_agent_id,
                }
            )

            logger.info(
                f"Initial post allocation: poster_type='{poster_type}' -> agent_id={matched_agent_id}"
            )

        event_config.initial_posts = updated_posts
        return event_config

    def _generate_agent_configs_batch(
        self,
        context: str,
        entities: List[EntityNode],
        start_idx: int,
        simulation_requirement: str,
    ) -> List[AgentActivityConfig]:
        """Batch generationAgentConfiguration"""

        # Build entity information (using configured digest length)
        entity_list = []
        summary_len = self.AGENT_SUMMARY_LENGTH
        for i, e in enumerate(entities):
            entity_list.append(
                {
                    "agent_id": start_idx + i,
                    "entity_name": e.name,
                    "entity_type": e.get_entity_type() or "Unknown",
                    "summary": e.summary[:summary_len] if e.summary else "",
                }
            )

        prompt = f"""Based on the following information, generate a social media activity configuration for each entity.

Simulation requirements: {simulation_requirement}

## Entity list
```json
{json.dumps(entity_list, ensure_ascii=False, indent=2)}
```

## Task
Generate activity configuration for each entity, note:
- **The time is consistent with Western people’s schedule**: early morning0-5There is almost no activity at night19-22most active point
- **official agency**University/GovernmentAgency): low activity(0.1-0.3), working hours(9-17)active, slow to respond(60-240minute), high influence(2.5-3.0)
- **media**MediaOutlet): Active(0.4-0.6), all-day activities(8-23), fast response(5-30minute), high influence(2.0-2.5)
- **personal**Student/Person/Alumni): high activity(0.6-0.9), main evening event(18-23), fast response(1-15minute), low influence(0.8-1.2)
- **public figure/expert**: Active(0.4-0.6), medium to high influence(1.5-2.0)

returnJSONformat (nomarkdown
{{
    "agent_configs": [
        {{
            "agent_id": <Must match the input>,
            "activity_level": <0.0-1.0>,
            "posts_per_hour": <Posting frequency>,
            "comments_per_hour": <Comment frequency>,
            "active_hours": [<Active hours list, taking Western people’s schedule into consideration>],
            "response_delay_min": <Minimum response delay in minutes>,
            "response_delay_max": <Maximum response delay in minutes>,
            "sentiment_bias": <-1.0arrive1.0>,
            "stance": "<supportive/opposing/neutral/observer>",
            "influence_weight": <influence weight>
        }},
        ...
    ]
}}"""

        system_prompt = "You are an expert in analyzing social media behavior. Return pureJSON, the configuration must conform to Western people’s work and rest habits."

        try:
            result = self._call_llm_with_retry(prompt, system_prompt)
            llm_configs = {
                cfg["agent_id"]: cfg for cfg in result.get("agent_configs", [])
            }
        except Exception as e:
            logger.warning(
                f"Agentconfigure batchLLMBuild failed: {e}, Generate using rules"
            )
            llm_configs = {}

        # buildAgentActivityConfigobject
        configs = []
        for i, entity in enumerate(entities):
            agent_id = start_idx + i
            cfg = llm_configs.get(agent_id, {})

            # ifLLMNot generated, generated using rules
            if not cfg:
                cfg = self._generate_agent_config_by_rule(entity)

            config = AgentActivityConfig(
                agent_id=agent_id,
                entity_uuid=entity.uuid,
                entity_name=entity.name,
                entity_type=entity.get_entity_type() or "Unknown",
                activity_level=cfg.get("activity_level", 0.5),
                posts_per_hour=cfg.get("posts_per_hour", 0.5),
                comments_per_hour=cfg.get("comments_per_hour", 1.0),
                active_hours=cfg.get("active_hours", list(range(9, 23))),
                response_delay_min=cfg.get("response_delay_min", 5),
                response_delay_max=cfg.get("response_delay_max", 60),
                sentiment_bias=cfg.get("sentiment_bias", 0.0),
                stance=cfg.get("stance", "neutral"),
                influence_weight=cfg.get("influence_weight", 1.0),
            )
            configs.append(config)

        return configs

    def _generate_agent_config_by_rule(self, entity: EntityNode) -> Dict[str, Any]:
        """Generate a single based on rulesAgentConfiguration (Western people’s work and rest)"""
        entity_type = (entity.get_entity_type() or "Unknown").lower()

        if entity_type in ["university", "governmentagency", "ngo"]:
            # Official agency: working time events, low frequency, high impact
            return {
                "activity_level": 0.2,
                "posts_per_hour": 0.1,
                "comments_per_hour": 0.05,
                "active_hours": list(range(9, 18)),  # 9:00-17:59
                "response_delay_min": 60,
                "response_delay_max": 240,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 3.0,
            }
        elif entity_type in ["mediaoutlet"]:
            # Media: All-day events, medium frequency, high impact
            return {
                "activity_level": 0.5,
                "posts_per_hour": 0.8,
                "comments_per_hour": 0.3,
                "active_hours": list(range(7, 24)),  # 7:00-23:59
                "response_delay_min": 5,
                "response_delay_max": 30,
                "sentiment_bias": 0.0,
                "stance": "observer",
                "influence_weight": 2.5,
            }
        elif entity_type in ["professor", "expert", "official"]:
            # expert/Professor: Work+Evening activities, moderate frequency
            return {
                "activity_level": 0.4,
                "posts_per_hour": 0.3,
                "comments_per_hour": 0.5,
                "active_hours": list(range(8, 22)),  # 8:00-21:59
                "response_delay_min": 15,
                "response_delay_max": 90,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 2.0,
            }
        elif entity_type in ["student"]:
            # Students: Mainly in the evening, high frequency
            return {
                "activity_level": 0.8,
                "posts_per_hour": 0.6,
                "comments_per_hour": 1.5,
                "active_hours": [
                    8,
                    9,
                    10,
                    11,
                    12,
                    13,
                    18,
                    19,
                    20,
                    21,
                    22,
                    23,
                ],  # morning+evening
                "response_delay_min": 1,
                "response_delay_max": 15,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 0.8,
            }
        elif entity_type in ["alumni"]:
            # Alumni: Mainly in the evening
            return {
                "activity_level": 0.6,
                "posts_per_hour": 0.4,
                "comments_per_hour": 0.8,
                "active_hours": [12, 13, 19, 20, 21, 22, 23],  # Lunch break+evening
                "response_delay_min": 5,
                "response_delay_max": 30,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 1.0,
            }
        else:
            # Ordinary People: Evening Peak
            return {
                "activity_level": 0.7,
                "posts_per_hour": 0.5,
                "comments_per_hour": 1.2,
                "active_hours": [
                    9,
                    10,
                    11,
                    12,
                    13,
                    18,
                    19,
                    20,
                    21,
                    22,
                    23,
                ],  # daytime+evening
                "response_delay_min": 2,
                "response_delay_max": 20,
                "sentiment_bias": 0.0,
                "stance": "neutral",
                "influence_weight": 1.0,
            }
