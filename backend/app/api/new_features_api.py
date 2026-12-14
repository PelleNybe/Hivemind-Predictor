# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB


import os
import shutil
import uuid
import json
import sqlite3
import re
from collections import Counter
from flask import jsonify, request
from concurrent.futures import ThreadPoolExecutor

from .simulation import simulation_bp
from ..services.simulation_runner import SimulationRunner
from ..utils.logger import get_logger
from ..utils.security import is_safe_id

# In-memory cache for forensics to avoid spamming the LLM
_FORENSICS_CACHE = {}
_COGNITIVE_CACHE = {}

logger = get_logger("hivemind.new_features")


# Feature 1: Simulation Replay Engine (Playback endpoint)
@simulation_bp.route("/<simulation_id>/replay", methods=["GET"])
def simulation_replay(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    events = []

    def fetch_events(db_path, platform):
        if not os.path.exists(db_path):
            return
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT id, user_id, content, created_at FROM post ORDER BY created_at ASC"
                )
                for row in cursor.fetchall():
                    events.append(
                        {
                            "id": row["id"],
                            "platform": platform,
                            "type": "post",
                            "agent": row["user_id"],
                            "content": row["content"],
                            "timestamp": row["created_at"],
                        }
                    )
            except sqlite3.OperationalError:
                pass
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        executor.submit(fetch_events, twitter_db, "twitter")
        executor.submit(fetch_events, reddit_db, "reddit")

    events.sort(key=lambda x: x["timestamp"] if x["timestamp"] else "")
    return jsonify({"success": True, "events": events})


# Feature 2: Agent Relationship Network (Adjacency Matrix)
@simulation_bp.route("/<simulation_id>/network", methods=["GET"])
def get_relationship_network(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    nodes = set()
    links = {}

    def fetch_network(db_path):
        if not os.path.exists(db_path):
            return
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT c.user_id as source, p.user_id as target FROM comment c JOIN post p ON c.post_id = p.id"
                )
                for row in cursor.fetchall():
                    source = row["source"]
                    target = row["target"]
                    nodes.add(source)
                    nodes.add(target)
                    pair = tuple(sorted([source, target]))
                    if source != target:
                        links[pair] = links.get(pair, 0) + 1
            except sqlite3.OperationalError:
                pass
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        executor.submit(fetch_network, twitter_db)
        executor.submit(fetch_network, reddit_db)

    graph = {
        "nodes": [{"id": n} for n in nodes],
        "links": [
            {"source": k[0], "target": k[1], "weight": v} for k, v in links.items()
        ],
    }
    return jsonify({"success": True, "network": graph})


# Feature 3: Topic Trend Analyzer
@simulation_bp.route("/<simulation_id>/trends", methods=["GET"])
def get_topic_trends(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    all_text = ""

    def fetch_text(db_path):
        nonlocal all_text
        if not os.path.exists(db_path):
            return
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT content FROM post")
                for row in cursor.fetchall():
                    all_text += " " + (row[0] or "")
            except sqlite3.OperationalError:
                pass
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        f1 = executor.submit(fetch_text, twitter_db)
        f2 = executor.submit(fetch_text, reddit_db)
        f1.result()
        f2.result()

    words = re.findall(r"\b[a-zA-Z]{5,}\b", all_text.lower())
    stop_words = {
        "their",
        "there",
        "about",
        "would",
        "these",
        "other",
        "which",
        "could",
    }
    filtered = [w for w in words if w not in stop_words]
    counts = Counter(filtered)
    top_trends = [{"topic": k, "count": v} for k, v in counts.most_common(10)]

    return jsonify({"success": True, "trends": top_trends})


# Feature 4: Influence Leaderboard
@simulation_bp.route("/<simulation_id>/leaderboard", methods=["GET"])
def get_influence_leaderboard(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    scores = {}

    def fetch_scores(db_path):
        if not os.path.exists(db_path):
            return
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT user_id, COUNT(*) FROM post GROUP BY user_id")
                for row in cursor.fetchall():
                    scores[row[0]] = scores.get(row[0], 0) + (row[1] * 10)
                cursor.execute("SELECT user_id, COUNT(*) FROM comment GROUP BY user_id")
                for row in cursor.fetchall():
                    scores[row[0]] = scores.get(row[0], 0) + (row[1] * 5)
            except sqlite3.OperationalError:
                pass
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        f1 = executor.submit(fetch_scores, twitter_db)
        f2 = executor.submit(fetch_scores, reddit_db)
        f1.result()
        f2.result()

    leaderboard = [
        {"agent": k, "score": v}
        for k, v in sorted(scores.items(), key=lambda item: item[1], reverse=True)[:10]
    ]
    return jsonify({"success": True, "leaderboard": leaderboard})


# Feature 5: Anomaly Detection Alerts
@simulation_bp.route("/<simulation_id>/anomalies", methods=["GET"])
def get_anomalies(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")

    anomalies = []

    if os.path.exists(twitter_db):
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(twitter_db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT user_id, COUNT(*) as c FROM post GROUP BY user_id HAVING c > 10"
                )
                for row in cursor.fetchall():
                    anomalies.append(
                        {
                            "type": "Hyperactivity",
                            "description": f"Agent {row['user_id']} has an unusually high posting rate ({row['c']} posts).",
                            "severity": "High",
                        }
                    )
            except sqlite3.OperationalError:
                pass
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    return jsonify({"success": True, "anomalies": anomalies})


# Original Feature 1: Chronos Snapshot
@simulation_bp.route("/<simulation_id>/snapshot", methods=["POST"])
def create_snapshot(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")
    twitter_snap = os.path.join(sim_dir, "twitter_snapshot.db")
    reddit_snap = os.path.join(sim_dir, "reddit_snapshot.db")

    if not os.path.exists(twitter_db) and not os.path.exists(reddit_db):
        return jsonify({"success": False, "error": "No running simulation found"}), 404

    try:
        import shutil

        if os.path.exists(twitter_db):
            shutil.copy2(twitter_db, twitter_snap)
        if os.path.exists(reddit_db):
            shutil.copy2(reddit_db, reddit_snap)

        state = SimulationRunner.get_run_state(simulation_id)
        if state:
            with open(
                os.path.join(sim_dir, "snapshot_meta.json"), "w", encoding="utf-8"
            ) as f:
                json.dump(
                    {
                        "twitter_round": state.twitter_current_round,
                        "reddit_round": state.reddit_current_round,
                    },
                    f,
                )

        return jsonify({"success": True, "message": "Snapshot created successfully"})
    except Exception as e:
        logger.error(f"Snapshot error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@simulation_bp.route("/<simulation_id>/snapshot/restore", methods=["POST"])
def restore_snapshot(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")
    twitter_snap = os.path.join(sim_dir, "twitter_snapshot.db")
    reddit_snap = os.path.join(sim_dir, "reddit_snapshot.db")

    try:
        import shutil

        if os.path.exists(twitter_snap):
            shutil.copy2(twitter_snap, twitter_db)
        if os.path.exists(reddit_snap):
            shutil.copy2(reddit_snap, reddit_db)
        return jsonify({"success": True, "message": "Snapshot restored successfully"})
    except Exception as e:
        logger.error(f"Restore error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# Original Feature 3: Memetic Infection Tracker
@simulation_bp.route("/<simulation_id>/memetic_tracker", methods=["GET"])
def memetic_tracker(simulation_id: str):
    keyword = request.args.get("keyword", "").lower()
    if not keyword or not is_safe_id(simulation_id):
        return jsonify({"success": False, "data": []})

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    total_twitter = 0
    infected_twitter = 0
    conn = None
    try:
        if os.path.exists(twitter_db):
            conn = None
            conn = sqlite3.connect(twitter_db)
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT COUNT(DISTINCT user_id) FROM post")
                total_twitter = cursor.fetchone()[0] or 0
                escaped_keyword = (
                    keyword.replace("\\", "\\\\")
                    .replace("%", "\\%")
                    .replace("_", "\\_")
                )
                cursor.execute(
                    "SELECT DISTINCT user_id FROM post WHERE LOWER(content) LIKE ? ESCAPE '\\'",
                    (f"%{escaped_keyword}%",),
                )
                infected_twitter = len(cursor.fetchall())
            except sqlite3.OperationalError:
                pass
    finally:
        if conn:
            if "conn" in locals() and conn:
                conn.close()

    total_reddit = 0
    infected_reddit = 0
    conn = None
    try:
        if os.path.exists(reddit_db):
            conn = None
            conn = sqlite3.connect(reddit_db)
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT COUNT(DISTINCT user_id) FROM post")
                total_reddit = cursor.fetchone()[0] or 0
                escaped_keyword = (
                    keyword.replace("\\", "\\\\")
                    .replace("%", "\\%")
                    .replace("_", "\\_")
                )
                cursor.execute(
                    "SELECT DISTINCT user_id FROM post WHERE LOWER(content) LIKE ? ESCAPE '\\'",
                    (f"%{escaped_keyword}%",),
                )
                infected_reddit = len(cursor.fetchall())
            except sqlite3.OperationalError:
                pass
    finally:
        if conn:
            if "conn" in locals() and conn:
                conn.close()

    total_agents = total_twitter + total_reddit
    if total_agents == 0:
        total_agents = 1
    total_infected = infected_twitter + infected_reddit
    infection_rate = min(100.0, (total_infected / total_agents) * 100.0)

    return jsonify(
        {
            "success": True,
            "keyword": keyword,
            "infected_count": total_infected,
            "infection_rate": infection_rate,
            "total_active_agents": total_agents,
        }
    )


# Original Feature 5: Global Volatility Index
@simulation_bp.route("/<simulation_id>/volatility", methods=["GET"])
def get_volatility(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "volatility": 0, "status": "Calm"})

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    recent_posts = 0
    total_comments = 0

    def fetch_vol(db_path):
        nonlocal recent_posts, total_comments
        if not os.path.exists(db_path):
            return
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT COUNT(*) FROM post")
                recent_posts += cursor.fetchone()[0] or 0
                cursor.execute("SELECT COUNT(*) FROM comment")
                total_comments += cursor.fetchone()[0] or 0
            except sqlite3.OperationalError:
                pass
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        f1 = executor.submit(fetch_vol, twitter_db)
        f2 = executor.submit(fetch_vol, reddit_db)
        f1.result()
        f2.result()

    raw_vol = (recent_posts * 2.5) + (total_comments * 0.5)
    volatility = min(100.0, raw_vol)

    status = "Calm"
    if volatility > 80:
        status = "Panic/Euphoria"
    elif volatility > 50:
        status = "Volatile"
    elif volatility > 25:
        status = "Tense"

    return jsonify(
        {"success": True, "volatility": round(volatility, 1), "status": status}
    )


# Original Feature 2 & 4: Cognitive X-Ray
@simulation_bp.route(
    "/<simulation_id>/agent/<agent_name>/cognitive_state", methods=["GET"]
)
def get_cognitive_state(simulation_id: str, agent_name: str):
    if not is_safe_id(simulation_id) or not is_safe_id(agent_name):
        return jsonify(
            {"success": False, "error": "Invalid simulation_id or agent_name format"}
        ), 400

    act_content = None
    try:
        state = SimulationRunner.get_run_state(simulation_id)

        # Analyze the latest actions of the agent
        agent_actions = [
            a
            for a in (
                state.actions
                if hasattr(state, "actions")
                else (state.get("actions", []) if isinstance(state, dict) else [])
            )
            if (a.get("agent") if isinstance(a, dict) else getattr(a, "agent", None))
            == agent_name
        ]

        current_trait = "Analytical"
        mutated = False

        # Calculate real psychometric data based on actions
        influence_score = 0
        memory_nodes = len(agent_actions)
        polarization = 0.0
        recent_memories = []

        sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
        twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
        reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

        def fetch_agent_influence(db_path):
            if not os.path.exists(db_path):
                return 0
            conn = None
            try:
                conn = None
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                try:
                    cursor.execute(
                        "SELECT COUNT(*) FROM post WHERE user_id = ?", (agent_name,)
                    )
                    posts = cursor.fetchone()[0] or 0
                    cursor.execute(
                        "SELECT COUNT(*) FROM comment WHERE user_id = ?", (agent_name,)
                    )
                    comments = cursor.fetchone()[0] or 0
                    return (posts * 10) + (comments * 5)
                except sqlite3.OperationalError:
                    return 0
            finally:
                if conn:
                    if "conn" in locals() and conn:
                        conn.close()

        influence_score += fetch_agent_influence(twitter_db)
        influence_score += fetch_agent_influence(reddit_db)

        # Retrieve recent memories from actions
        for a in reversed(agent_actions[-3:]):
            recent_memories.append(
                (
                    a.get("content", "")
                    if isinstance(a, dict)
                    else getattr(a, "content", "")
                )
            )

        # Default fallback if no actions
        radar_data = [
            {"axis": "Openness", "value": 0.5},
            {"axis": "Aggression", "value": 0.3},
            {"axis": "Influence", "value": 0.4},
            {"axis": "Resilience", "value": 0.7},
            {"axis": "Logic", "value": 0.8},
            {"axis": "Emotion", "value": 0.4},
        ]

        if agent_actions:
            latest_action = agent_actions[-1]
            act_content = (
                latest_action.get("content", "")
                if isinstance(latest_action, dict)
                else getattr(latest_action, "content", "")
            ).lower()

            anxious_words = [
                "!",
                "shocking",
                "urgent",
                "breaking",
                "panic",
                "fear",
                "scared",
            ]
            optimistic_words = [
                "agree",
                "good",
                "great",
                "excellent",
                "amazing",
                "love",
                "hope",
                "yes",
                "support",
            ]
            skeptical_words = [
                "disagree",
                "fake",
                "doubt",
                "unlikely",
                "lie",
                "false",
                "wrong",
                "but",
                "however",
            ]
            logic_words = [
                "because",
                "therefore",
                "think",
                "analyze",
                "data",
                "fact",
                "evidence",
                "reason",
            ]
            aggression_words = [
                "stupid",
                "idiot",
                "hate",
                "fight",
                "attack",
                "destroy",
                "bad",
                "worst",
            ]
            openness_words = [
                "maybe",
                "possible",
                "interesting",
                "wonder",
                "curious",
                "explore",
                "new",
            ]

            all_content = " ".join(
                [
                    (
                        a.get("content", "")
                        if isinstance(a, dict)
                        else getattr(a, "content", "")
                    ).lower()
                    for a in agent_actions[-10:]
                ]
            )

            def score(words_list, max_val=0.9, min_val=0.1):
                count = sum(all_content.count(w) for w in words_list)
                val = min_val + (count / max(1, len(agent_actions))) * 0.5
                return min(max_val, val)

            radar_data = [
                {"axis": "Openness", "value": score(openness_words, 0.9, 0.3)},
                {"axis": "Aggression", "value": score(aggression_words, 0.9, 0.1)},
                {"axis": "Influence", "value": score(["!", "?"], 0.9, 0.2)},
                {"axis": "Resilience", "value": score(optimistic_words, 0.9, 0.4)},
                {"axis": "Logic", "value": score(logic_words, 0.9, 0.3)},
                {
                    "axis": "Emotion",
                    "value": score(anxious_words + aggression_words, 0.9, 0.2),
                },
            ]

            anxious_score = sum(1 for w in anxious_words if w in act_content)
            optimistic_score = sum(1 for w in optimistic_words if w in act_content)
            skeptical_score = sum(1 for w in skeptical_words if w in act_content)

            # Simple polarization calculation based on action content sentiment distribution
            polarization = min(
                1.0,
                max(
                    -1.0,
                    (optimistic_score - anxious_score - skeptical_score)
                    / max(1, len(act_content.split()))
                    * 5.0,
                ),
            )

            if (
                anxious_score >= optimistic_score
                and anxious_score >= skeptical_score
                and anxious_score > 0
            ):
                current_trait = "Anxious"
            elif optimistic_score >= skeptical_score and optimistic_score > 0:
                current_trait = "Optimistic"
            elif skeptical_score > 0:
                current_trait = "Skeptical"
            else:
                current_trait = "Analytical"

            if len(agent_actions) > 5:
                first_action = (
                    agent_actions[0].get("content", "")
                    if isinstance(agent_actions[0], dict)
                    else getattr(agent_actions[0], "content", "")
                ).lower()
                first_anx = sum(1 for w in anxious_words if w in first_action)
                first_opt = sum(1 for w in optimistic_words if w in first_action)
                first_skp = sum(1 for w in skeptical_words if w in first_action)

                first_trait = "Analytical"
                if first_anx >= first_opt and first_anx >= first_skp and first_anx > 0:
                    first_trait = "Anxious"
                elif first_opt >= first_skp and first_opt > 0:
                    first_trait = "Optimistic"
                elif first_skp > 0:
                    first_trait = "Skeptical"

                if first_trait != current_trait:
                    mutated = True
    except Exception as e:
        logger.error(f"Error fetching cognitive state: {e}")
        current_trait = "Unknown"
        mutated = False
        influence_score = 0
        memory_nodes = 0
        polarization = 0.0
        recent_memories = []
        radar_data = [
            {"axis": "Openness", "value": 0.5},
            {"axis": "Aggression", "value": 0.5},
            {"axis": "Influence", "value": 0.5},
            {"axis": "Resilience", "value": 0.5},
            {"axis": "Logic", "value": 0.5},
            {"axis": "Emotion", "value": 0.5},
        ]

    return jsonify(
        {
            "success": True,
            "agent": agent_name,
            "inner_monologue": f"Based on my recent observations: {act_content[:50]}..."
            if act_content
            else "I need more information to form an opinion.",
            "current_dominant_trait": current_trait,
            "has_mutated": mutated,
            "mutation_note": "Experienced sudden narrative shift" if mutated else "",
            "radar_data": radar_data,
            "influence": influence_score,
            "memory_nodes": memory_nodes,
            "polarization": polarization,
            "recent_memories": recent_memories,
        }
    )


# Feature: Timeline Forking


@simulation_bp.route("/<simulation_id>/fork", methods=["POST"])
def fork_simulation(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    if not os.path.exists(sim_dir):
        return jsonify({"success": False, "error": "Simulation not found"}), 404

    new_id = f"fork_{uuid.uuid4().hex[:8]}"
    new_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, new_id)

    try:
        shutil.copytree(sim_dir, new_dir)
        return jsonify(
            {
                "success": True,
                "new_id": new_id,
                "message": "Simulation successfully forked.",
            }
        )
    except Exception as e:
        logger.error(f"Fork failed: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# Feature: Global Event Broadcast
@simulation_bp.route("/<simulation_id>/broadcast", methods=["POST"])
def broadcast_event(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"success": False, "error": "Missing message"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    if not os.path.exists(twitter_db):
        return jsonify(
            {"success": False, "error": "Simulation not found or databases missing"}
        ), 404

    message = data["message"]

    def inject(db_path):
        conn = None
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO post (id, user_id, content, created_at)
                VALUES (?, ?, ?, datetime('now'))
            """,
                (
                    uuid.uuid4().hex,
                    "SYSTEM_BROADCAST",
                    f"[URGENT BROADCAST]: {message}",
                ),
            )
            conn.commit()
        except Exception as e:
            logger.error(f"Failed to inject broadcast into {db_path}: {e}")
        finally:
            if "conn" in locals() and conn:
                conn.close()

    inject(twitter_db)
    inject(reddit_db)

    return jsonify({"success": True, "message": "Broadcast injected successfully."})


# Feature: Agent Faction Detection
@simulation_bp.route("/<simulation_id>/factions", methods=["GET"])
def get_factions(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")

    if not os.path.exists(twitter_db):
        return jsonify({"success": False, "error": "Simulation not found"}), 404

    interactions = Counter()
    conn = None
    try:
        conn = None
        conn = sqlite3.connect(twitter_db)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.user_id, p.user_id
            FROM comment c
            JOIN post p ON c.post_id = p.id
            WHERE c.user_id != p.user_id
        """)
        for row in cursor.fetchall():
            pair = tuple(sorted([row[0], row[1]]))
            interactions[pair] += 1

        factions = []
        for pair, count in interactions.most_common(10):
            if count > 1:
                factions.append(
                    {"agent1": pair[0], "agent2": pair[1], "strength": count}
                )
        return jsonify({"success": True, "factions": factions})
    except Exception as e:
        logger.error(f"Failed to detect factions: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn:
            if "conn" in locals() and conn:
                conn.close()


# Feature: Automated AI News Digest
@simulation_bp.route("/<simulation_id>/news_digest", methods=["GET"])
def get_news_digest(simulation_id: str):
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")

    if not os.path.exists(twitter_db):
        return jsonify({"success": False, "error": "Simulation not found"}), 404

    conn = None
    try:
        conn = None
        conn = sqlite3.connect(twitter_db)
        cursor = conn.cursor()

        # Get posts with the most comments (basic engagement metric)
        cursor.execute("""
            SELECT p.content, p.user_id, COUNT(c.id) as comment_count
            FROM post p
            LEFT JOIN comment c ON p.id = c.post_id
            GROUP BY p.id
            ORDER BY comment_count DESC
            LIMIT 5
        """)
        top_posts = cursor.fetchall()

        digest = []
        for post in top_posts:
            digest.append(
                {"content": post[0], "author": post[1], "engagement": post[2]}
            )

        return jsonify({"success": True, "digest": digest})
    except Exception as e:
        logger.error(f"Failed to generate digest: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn:
            if "conn" in locals() and conn:
                conn.close()


# Feature: Agent Trajectory Export
@simulation_bp.route("/<simulation_id>/agent/<agent_name>/export", methods=["GET"])
def export_agent(simulation_id: str, agent_name: str):
    if not is_safe_id(simulation_id) or not is_safe_id(agent_name):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")

    if not os.path.exists(twitter_db):
        return jsonify({"success": False, "error": "Simulation not found"}), 404

    export_data = {"agent": agent_name, "posts": [], "comments": []}

    conn = None
    try:
        conn = None
        conn = sqlite3.connect(twitter_db)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            "SELECT content, created_at FROM post WHERE user_id = ? ORDER BY created_at ASC",
            (agent_name,),
        )
        for row in cursor.fetchall():
            export_data["posts"].append(dict(row))

        cursor.execute(
            "SELECT content, created_at FROM comment WHERE user_id = ? ORDER BY created_at ASC",
            (agent_name,),
        )
        for row in cursor.fetchall():
            export_data["comments"].append(dict(row))

        return jsonify({"success": True, "data": export_data})
    except Exception as e:
        logger.error(f"Export failed: {e}")
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        if conn:
            if "conn" in locals() and conn:
                conn.close()


# Feature 2: Graph-Driven "Agent Subconscious" (Latent Intent Discovery)
@simulation_bp.route("/<simulation_id>/latent-graph", methods=["GET"])
def get_latent_graph(simulation_id: str):
    """
    Analyzes the implicit relationships between agents based on interaction frequency.
    Returns nodes (agents) and links (relationships weighted by interaction).
    """
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    if not os.path.exists(twitter_db) and not os.path.exists(reddit_db):
        return jsonify(
            {"success": False, "error": "Simulation databases not found"}
        ), 404

    nodes_dict = {}
    links_dict = Counter()

    def process_interactions(db_path):
        if not os.path.exists(db_path):
            return

        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Extract unique agents
            cursor.execute(
                "SELECT DISTINCT user_id FROM post UNION SELECT DISTINCT user_id FROM comment"
            )
            for row in cursor.fetchall():
                agent_id = str(row[0])
                if agent_id not in nodes_dict:
                    nodes_dict[agent_id] = {"id": agent_id, "group": 1, "activity": 0}

            # Calculate activity
            cursor.execute("SELECT user_id, count(*) FROM post GROUP BY user_id")
            for row in cursor.fetchall():
                nodes_dict[str(row[0])]["activity"] += row[1] * 2

            cursor.execute("SELECT user_id, count(*) FROM comment GROUP BY user_id")
            for row in cursor.fetchall():
                nodes_dict[str(row[0])]["activity"] += row[1]

            # Find interactions: Agent A commenting on Agent B's post
            cursor.execute("""
                SELECT c.user_id, p.user_id, count(*) as weight
                FROM comment c
                JOIN post p ON c.post_id = p.id
                WHERE c.user_id != p.user_id
                GROUP BY c.user_id, p.user_id
            """)
            for row in cursor.fetchall():
                source = str(row[0])
                target = str(row[1])
                weight = row[2]

                # Create an undirected link by sorting the pair
                pair = tuple(sorted([source, target]))
                links_dict[pair] += weight

        except Exception as e:
            logger.error(f"Error processing latent graph for {db_path}: {e}")
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    # Use ThreadPoolExecutor to prevent blocking if scanning multiple DBs

    with ThreadPoolExecutor(max_workers=2) as executor:
        executor.submit(process_interactions, twitter_db)
        executor.submit(process_interactions, reddit_db)

    nodes = list(nodes_dict.values())
    links = [
        {"source": pair[0], "target": pair[1], "value": weight}
        for pair, weight in links_dict.items()
    ]

    # Basic community detection (greedy modularity clustering simulation)
    # Assign groups based on strongest link to visualize echo chambers
    for link in sorted(links, key=lambda x: x["value"], reverse=True):
        source_node = nodes_dict.get(link["source"])
        target_node = nodes_dict.get(link["target"])
        if source_node and target_node:
            if source_node["group"] == 1 and target_node["group"] != 1:
                source_node["group"] = target_node["group"]
            elif target_node["group"] == 1 and source_node["group"] != 1:
                target_node["group"] = source_node["group"]
            elif source_node["group"] == 1 and target_node["group"] == 1:
                # Create new group
                new_group = max([n["group"] for n in nodes] + [0]) + 1
                source_node["group"] = new_group
                target_node["group"] = new_group

    return jsonify({"success": True, "graph": {"nodes": nodes, "links": links}})


# Feature 3: "God Mode" Live Parameter Tuning
@simulation_bp.route("/<simulation_id>/god-mode", methods=["POST"])
def update_god_mode_params(simulation_id: str):
    """
    Dynamically alter global simulation physics (e.g., info propagation speed)
    while the simulation is running via IPC.
    """
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    data = request.get_json()
    if not data or not isinstance(data.get("params"), dict):
        return jsonify({"success": False, "error": "Missing params dictionary"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    if not os.path.exists(sim_dir):
        return jsonify({"success": False, "error": "Simulation not found"}), 404

    from ..services.simulation_ipc import SimulationIPCClient

    ipc_client = SimulationIPCClient(sim_dir)

    if not ipc_client.check_env_alive():
        # If not alive, just update the config file directly
        config_path = os.path.join(sim_dir, "simulation_config.json")
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)

            if "global_parameters" not in config:
                config["global_parameters"] = {}

            for k, v in data["params"].items():
                config["global_parameters"][k] = v

            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)

            return jsonify(
                {"success": True, "message": "Updated offline config parameters."}
            )
        return jsonify(
            {"success": False, "error": "Environment is offline and config missing"}
        ), 400

    try:
        response = ipc_client.send_update_global_param(params=data["params"])
        if response.status.value == "completed":
            return jsonify(
                {"success": True, "message": "Global parameters updated successfully."}
            )
        else:
            return jsonify(
                {
                    "success": False,
                    "error": response.error or "Failed to update parameters.",
                }
            )
    except Exception as e:
        logger.error(f"God Mode update failed: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# Feature 4: Temporal Replay with "ReportAgent" Forensic Narration
@simulation_bp.route("/<simulation_id>/forensics", methods=["GET"])
def get_forensic_narration(simulation_id: str):
    """
    Generates a forensic, conversational narrative explaining why agents took
    specific actions at a given timestamp, using a snapshot of their state.
    """
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid ID format"}), 400

    timestamp = request.args.get("timestamp")
    if not timestamp:
        return jsonify({"success": False, "error": "Missing timestamp"}), 400

    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
    reddit_db = os.path.join(sim_dir, "reddit_simulation.db")

    if not os.path.exists(twitter_db) and not os.path.exists(reddit_db):
        return jsonify(
            {"success": False, "error": "Simulation databases not found"}
        ), 404

    actions = []

    def fetch_actions(db_path, platform):
        if not os.path.exists(db_path):
            return
        conn = None
        try:
            conn = None
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            # Fetch actions roughly around this timestamp (+/- 1 minute for context)
            cursor.execute(
                """
                SELECT user_id, content, created_at, 'post' as type
                FROM post
                WHERE datetime(created_at) >= datetime(?, '-1 minute')
                  AND datetime(created_at) <= datetime(?, '+1 minute')
                UNION ALL
                SELECT user_id, content, created_at, 'comment' as type
                FROM comment
                WHERE datetime(created_at) >= datetime(?, '-1 minute')
                  AND datetime(created_at) <= datetime(?, '+1 minute')
            """,
                (timestamp, timestamp, timestamp, timestamp),
            )
            for row in cursor.fetchall():
                actions.append(dict(row))
        except Exception as e:
            logger.error(f"Failed to fetch actions for forensics: {e}")
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        executor.submit(fetch_actions, twitter_db, "twitter")
        executor.submit(fetch_actions, reddit_db, "reddit")

    if not actions:
        return jsonify(
            {
                "success": True,
                "narration": f"The timeline around {timestamp} was relatively quiet. No significant agent actions were recorded on the primary network interfaces.",
            }
        )

    # Prepare context for the LLM
    context_str = "\n".join(
        [
            f"[{a['created_at']}] {a['user_id']} ({a['type']}): {a['content']}"
            for a in actions[:10]
        ]
    )

    try:
        from ..utils.llm_client import LLMClient

        system_prompt = """You are the ReportAgent, an omniscient forensic analyst observing a simulated parallel universe.
Your task is to analyze the provided snapshot of agent actions at a specific point in time and provide a conversational,
forensic narrative explaining *why* these events unfolded. Uncover hidden motivations, trace the spread of information,
and explain the psychological drivers behind the actions."""

        user_prompt = f"Analyze the following simulation events that occurred around {timestamp}:\n\n{context_str}\n\nProvide a concise (2-3 paragraphs) forensic narrative."

        llm = LLMClient()
        narration = llm.chat(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.5,
        )

        return jsonify(
            {"success": True, "narration": narration, "context_actions": len(actions)}
        )
    except Exception as e:
        logger.error(f"Failed to generate forensic narration: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


# Feature 5: Cross-Simulation Contagion (Inter-Sim Portals)
@simulation_bp.route("/universe/contagion", methods=["POST"])
def trigger_contagion():
    """
    Reads a high-impact event from a source simulation and dynamically injects it
    into a target simulation's run loop via IPC.
    """
    data = request.get_json() or {}
    source_sim_id = data.get("source_id")
    target_sim_id = data.get("target_id")
    event_content = data.get("event_content")

    if not is_safe_id(source_sim_id) or not is_safe_id(target_sim_id):
        return jsonify({"success": False, "error": "Invalid simulation IDs"}), 400

    if not event_content:
        # If no explicit content, find the most engaged post in source
        sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, source_sim_id)
        twitter_db = os.path.join(sim_dir, "twitter_simulation.db")
        if not os.path.exists(twitter_db):
            return jsonify(
                {"success": False, "error": "Source database not found"}
            ), 404

        conn = None
        try:
            conn = None
            conn = sqlite3.connect(twitter_db)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.content
                FROM post p
                LEFT JOIN comment c ON p.id = c.post_id
                GROUP BY p.id
                ORDER BY COUNT(c.id) DESC
                LIMIT 1
            """)
            row = cursor.fetchone()
            if row:
                event_content = row[0]
            else:
                return jsonify(
                    {
                        "success": False,
                        "error": "Source simulation has no events to leak.",
                    }
                ), 400
        except Exception as e:
            logger.error(f"Failed to read source for contagion: {e}")
            return jsonify({"success": False, "error": str(e)}), 500
        finally:
            if conn:
                if "conn" in locals() and conn:
                    conn.close()

    # Format the leaked event
    leaked_message = f"[CROSS-DIMENSIONAL LEAK]: {event_content}"

    # Inject into Target Simulation
    target_sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, target_sim_id)
    if not os.path.exists(target_sim_dir):
        return jsonify({"success": False, "error": "Target simulation not found"}), 404

    from ..services.simulation_ipc import SimulationIPCClient

    ipc_client = SimulationIPCClient(target_sim_dir)

    if not ipc_client.check_env_alive():
        # Inject directly into DB if environment is off
        twitter_db = os.path.join(target_sim_dir, "twitter_simulation.db")
        reddit_db = os.path.join(target_sim_dir, "reddit_simulation.db")

        def inject(db_path):
            if not os.path.exists(db_path):
                return
            conn = None
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            try:
                cursor.execute(
                    """
                    INSERT INTO post (id, user_id, content, created_at)
                    VALUES (?, ?, ?, datetime('now'))
                """,
                    (uuid.uuid4().hex, "SYSTEM_PORTAL", leaked_message),
                )
                conn.commit()
            except Exception:
                pass
            finally:
                if "conn" in locals() and conn:
                    conn.close()

        inject(twitter_db)
        inject(reddit_db)

        return jsonify(
            {
                "success": True,
                "message": "Contagion injected into sleeping database.",
                "leaked_event": event_content,
            }
        )

    try:
        response = ipc_client.send_inject_event(event_content=leaked_message)
        if response.status.value == "completed":
            return jsonify(
                {
                    "success": True,
                    "message": "Contagion successfully breached target simulation.",
                    "leaked_event": event_content,
                }
            )
        else:
            return jsonify({"success": False, "error": response.error}), 400
    except Exception as e:
        logger.error(f"Contagion injection failed: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@simulation_bp.route("/<simulation_id>/agent/<agent_name>/update", methods=["POST"])
def update_agent_profile(simulation_id: str, agent_name: str):
    """Update an agent's profile fields (background/bio, personality/persona, goals)."""
    if not is_safe_id(simulation_id):
        return jsonify({"success": False, "error": "Invalid simulation ID"}), 400

    data = request.get_json(silent=True) or {}
    sim_dir = os.path.join(SimulationRunner.RUN_STATE_DIR, simulation_id)
    reddit_path = os.path.join(sim_dir, "reddit_profiles.json")

    updated = False
    if os.path.exists(reddit_path):
        try:
            with open(reddit_path, "r", encoding="utf-8") as f:
                profiles = json.load(f)
            if isinstance(profiles, list):
                for profile in profiles:
                    if (
                        str(profile.get("username", "")) == agent_name
                        or str(profile.get("name", "")) == agent_name
                        or str(profile.get("user_id", "")) == agent_name
                    ):
                        if "background" in data:
                            profile["bio"] = data["background"]
                        if "personality" in data:
                            profile["persona"] = data["personality"]
                        if "goals" in data:
                            profile["goals"] = data["goals"]
                        updated = True
                        break
                if updated:
                    with open(reddit_path, "w", encoding="utf-8") as f:
                        json.dump(profiles, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to update agent profile for {agent_name}: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

    return jsonify(
        {
            "success": True,
            "agent": agent_name,
            "persisted": updated,
            "updated_fields": {
                k: data[k] for k in ("background", "personality", "goals") if k in data
            },
        }
    )
