# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

# -----------------------------------------------------------------------------
# Attribution Notice:
# This module utilizes the CAMEL-OASIS simulation engine and CAMEL-AI framework
# for orchestrating multi-agent simulations on social platforms.
# -----------------------------------------------------------------------------

import sqlite3
from app.utils.profiler import profile_time  # noqa: E402

"""
OASISSimulation runner
Run the simulation in the background and log eachAgentactions to support real-time status monitoring
"""

import os  # noqa: E402
import sys  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import threading  # noqa: E402
import subprocess  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
import signal  # noqa: E402
import atexit  # noqa: E402
from typing import Dict, Any, List, Optional  # noqa: E402
from dataclasses import dataclass, field  # noqa: E402
from datetime import datetime  # noqa: E402
from enum import Enum  # noqa: E402
from queue import Queue  # noqa: E402

from ..utils.logger import get_logger  # noqa: E402
from ..utils.security import is_safe_id  # noqa: E402


from .zep_graph_memory_updater import ZepGraphMemoryManager  # noqa: E402
from .simulation_ipc import SimulationIPCClient  # noqa: E402


logger = get_logger("hivemind.simulation_runner")

# Flag whether a cleanup function has been registered
_cleanup_registered = False

# Platform detection
IS_WINDOWS = sys.platform == "win32"


class RunnerStatus(str, Enum):
    """Runner status"""

    IDLE = "idle"
    STARTING = "starting"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPING = "stopping"
    STOPPED = "stopped"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentAction:
    """Agentaction record"""

    round_num: int
    timestamp: str
    platform: str  # twitter / reddit
    agent_id: int
    agent_name: str
    action_type: str  # CREATE_POST, LIKE_POST, etc.
    action_args: Dict[str, Any] = field(default_factory=dict)
    result: Optional[str] = None
    success: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "round_num": self.round_num,
            "timestamp": self.timestamp,
            "platform": self.platform,
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "action_type": self.action_type,
            "action_args": self.action_args,
            "result": self.result,
            "success": self.success,
        }


@dataclass
class RoundSummary:
    """Summary of each round"""

    round_num: int
    start_time: str
    end_time: Optional[str] = None
    simulated_hour: int = 0
    twitter_actions: int = 0
    reddit_actions: int = 0
    active_agents: List[int] = field(default_factory=list)
    actions: List[AgentAction] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "round_num": self.round_num,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "simulated_hour": self.simulated_hour,
            "twitter_actions": self.twitter_actions,
            "reddit_actions": self.reddit_actions,
            "active_agents": self.active_agents,
            "actions_count": len(self.actions),
            "actions": [a.to_dict() for a in self.actions],
        }


@dataclass
class SimulationRunState:
    """Simulation running status (real-time)"""

    simulation_id: str
    runner_status: RunnerStatus = RunnerStatus.IDLE

    # progress information
    current_round: int = 0
    total_rounds: int = 0
    simulated_hours: int = 0
    total_simulation_hours: int = 0

    # Independent rounds and simulation times for each platform (for parallel display of dual platforms)
    twitter_current_round: int = 0
    reddit_current_round: int = 0
    twitter_simulated_hours: int = 0
    reddit_simulated_hours: int = 0

    # Platform status
    twitter_running: bool = False
    reddit_running: bool = False
    twitter_actions_count: int = 0
    reddit_actions_count: int = 0

    # Platform completion status (passed detection actions.jsonl in simulation_end event)
    twitter_completed: bool = False
    reddit_completed: bool = False

    # Summary of each round
    rounds: List[RoundSummary] = field(default_factory=list)

    # Recent actions (for front-end real-time display)
    recent_actions: List[AgentAction] = field(default_factory=list)
    max_recent_actions: int = 50

    # Timestamp
    started_at: Optional[str] = None
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None

    # error message
    error: Optional[str] = None

    # processID(for stop)
    process_pid: Optional[int] = None

    def add_action(self, action: AgentAction):
        """Add action to recent actions list"""
        self.recent_actions.insert(0, action)
        if len(self.recent_actions) > self.max_recent_actions:
            self.recent_actions = self.recent_actions[: self.max_recent_actions]

        if action.platform == "twitter":
            self.twitter_actions_count += 1
        else:
            self.reddit_actions_count += 1

        self.updated_at = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "simulation_id": self.simulation_id,
            "runner_status": self.runner_status.value,
            "current_round": self.current_round,
            "total_rounds": self.total_rounds,
            "simulated_hours": self.simulated_hours,
            "total_simulation_hours": self.total_simulation_hours,
            "progress_percent": round(
                self.current_round / max(self.total_rounds, 1) * 100, 1
            ),
            # Independent rounds and times for each platform
            "twitter_current_round": self.twitter_current_round,
            "reddit_current_round": self.reddit_current_round,
            "twitter_simulated_hours": self.twitter_simulated_hours,
            "reddit_simulated_hours": self.reddit_simulated_hours,
            "twitter_running": self.twitter_running,
            "reddit_running": self.reddit_running,
            "twitter_completed": self.twitter_completed,
            "reddit_completed": self.reddit_completed,
            "twitter_actions_count": self.twitter_actions_count,
            "reddit_actions_count": self.reddit_actions_count,
            "total_actions_count": self.twitter_actions_count
            + self.reddit_actions_count,
            "started_at": self.started_at,
            "updated_at": self.updated_at,
            "completed_at": self.completed_at,
            "error": self.error,
            "process_pid": self.process_pid,
        }

    def to_detail_dict(self) -> Dict[str, Any]:
        """Contains details of recent actions"""
        result = self.to_dict()
        result["recent_actions"] = [a.to_dict() for a in self.recent_actions]
        result["rounds_count"] = len(self.rounds)
        return result


class SimulationRunner:
    """
    Simulation runner (Powered by CAMEL-OASIS framework)

    Responsible:
    1. Run in background processOASISsimulation
    """
    """
    Simulation runner

    Responsible:
    1. Run in background processOASISsimulation
    2. Parse the running log and record eachAgentaction
    3. Provide real-time status query interface
    4. Support pause/stop/Recovery operation
    """

    # Running status storage directory
    RUN_STATE_DIR = os.path.join(os.path.dirname(__file__), "../../uploads/simulations")

    # script directory
    SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), "../../scripts")

    # Running status in memory
    _run_states: Dict[str, SimulationRunState] = {}
    _processes: Dict[str, subprocess.Popen] = {}
    _action_queues: Dict[str, Queue] = {}
    _monitor_threads: Dict[str, threading.Thread] = {}
    _stdout_files: Dict[str, Any] = {}  # storage stdout file handle
    _stderr_files: Dict[str, Any] = {}  # storage stderr file handle

    # Map memory update configuration
    _graph_memory_enabled: Dict[str, bool] = {}  # simulation_id -> enabled

    @classmethod
    def get_run_states_batch(
        cls, simulation_ids: List[str]
    ) -> Dict[str, Optional[SimulationRunState]]:
        """
        Batch get running statuses using a thread pool to avoid N+1 disk I/O.
        """
        result = {}
        unique_ids = list(set([sid for sid in simulation_ids if is_safe_id(sid)]))

        if not unique_ids:
            return result

        def _fetch(sid: str) -> tuple:
            # Check memory cache first
            if sid in cls._run_states:
                return (sid, cls._run_states[sid])
            # Load from file
            state = cls._load_run_state(sid)
            if state:
                cls._run_states[sid] = state
            return (sid, state)

        with ThreadPoolExecutor(max_workers=10) as executor:
            # Using map to process all requested IDs in parallel
            for sid, state in executor.map(_fetch, unique_ids):
                result[sid] = state

        return result

    @classmethod
    def get_run_state(cls, simulation_id: str) -> Optional[SimulationRunState]:
        """Get running status"""
        if not is_safe_id(simulation_id):
            return None

        if simulation_id in cls._run_states:
            return cls._run_states[simulation_id]

        # Try loading from file
        state = cls._load_run_state(simulation_id)
        if state:
            cls._run_states[simulation_id] = state
        return state

    @classmethod
    def _load_run_state(cls, simulation_id: str) -> Optional[SimulationRunState]:
        """Load running status from file"""
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        state_file = os.path.join(cls.RUN_STATE_DIR, simulation_id, "run_state.json")
        if not os.path.exists(state_file):
            return None

        try:
            with open(state_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            state = SimulationRunState(
                simulation_id=simulation_id,
                runner_status=RunnerStatus(data.get("runner_status", "idle")),
                current_round=data.get("current_round", 0),
                total_rounds=data.get("total_rounds", 0),
                simulated_hours=data.get("simulated_hours", 0),
                total_simulation_hours=data.get("total_simulation_hours", 0),
                # Independent rounds and times for each platform
                twitter_current_round=data.get("twitter_current_round", 0),
                reddit_current_round=data.get("reddit_current_round", 0),
                twitter_simulated_hours=data.get("twitter_simulated_hours", 0),
                reddit_simulated_hours=data.get("reddit_simulated_hours", 0),
                twitter_running=data.get("twitter_running", False),
                reddit_running=data.get("reddit_running", False),
                twitter_completed=data.get("twitter_completed", False),
                reddit_completed=data.get("reddit_completed", False),
                twitter_actions_count=data.get("twitter_actions_count", 0),
                reddit_actions_count=data.get("reddit_actions_count", 0),
                started_at=data.get("started_at"),
                updated_at=data.get("updated_at", datetime.now().isoformat()),
                completed_at=data.get("completed_at"),
                error=data.get("error"),
                process_pid=data.get("process_pid"),
            )

            # Load recent actions
            actions_data = data.get("recent_actions", [])
            for a in actions_data:
                state.recent_actions.append(
                    AgentAction(
                        round_num=a.get("round_num", 0),
                        timestamp=a.get("timestamp", ""),
                        platform=a.get("platform", ""),
                        agent_id=a.get("agent_id", 0),
                        agent_name=a.get("agent_name", ""),
                        action_type=a.get("action_type", ""),
                        action_args=a.get("action_args", {}),
                        result=a.get("result"),
                        success=a.get("success", True),
                    )
                )

            return state
        except Exception as e:
            logger.error(f"Failed to load running status: {str(e)}")
            return None

    @classmethod
    def _save_run_state(cls, state: SimulationRunState):
        """Save running status to file"""
        if not is_safe_id(state.simulation_id):
            raise ValueError(f"Invalid simulation_id format: {state.simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, state.simulation_id)
        os.makedirs(sim_dir, exist_ok=True)
        state_file = os.path.join(sim_dir, "run_state.json")

        data = state.to_detail_dict()

        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        cls._run_states[state.simulation_id] = state

    @classmethod
    def start_simulation(
        cls,
        simulation_id: str,
        platform: str = "parallel",  # twitter / reddit / parallel
        max_rounds: int = None,  # Maximum number of simulation rounds (optional, used to truncate simulations that are too long)
        enable_graph_memory_update: bool = False,  # Whether to update the event toZepAtlas
        graph_id: str = None,  # ZepAtlasID(required when map updates are enabled)
    ) -> SimulationRunState:
        """
        Start simulation

        Args:
            simulation_id: simulationID
            platform: Running platform (twitter/reddit/parallel)
            max_rounds: Maximum number of simulation rounds (optional, used to truncate simulations that are too long)
            enable_graph_memory_update: whether toAgentActivity updates toZepAtlas
            graph_id: ZepAtlasID(required when map updates are enabled)

        Returns:
            SimulationRunState
        """
        # Check if it is already running
        existing = cls.get_run_state(simulation_id)
        if existing and existing.runner_status in [
            RunnerStatus.RUNNING,
            RunnerStatus.STARTING,
        ]:
            raise ValueError(f"Simulation is already running: {simulation_id}")

        # Load simulation configuration
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        config_path = os.path.join(sim_dir, "simulation_config.json")

        if not os.path.exists(config_path):
            raise ValueError(
                "The simulation configuration does not exist, please call first /prepare interface"
            )

        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        # Initialize running status
        time_config = config.get("time_config", {})
        total_hours = time_config.get("total_simulation_hours", 72)
        minutes_per_round = time_config.get("minutes_per_round", 30)
        total_rounds = int(total_hours * 60 / minutes_per_round)

        # Truncate if maximum number of rounds is specified
        if max_rounds is not None and max_rounds > 0:
            original_rounds = total_rounds
            total_rounds = min(total_rounds, max_rounds)
            if total_rounds < original_rounds:
                logger.info(
                    f"Rounds truncated: {original_rounds} -> {total_rounds} (max_rounds={max_rounds})"
                )

        state = SimulationRunState(
            simulation_id=simulation_id,
            runner_status=RunnerStatus.STARTING,
            total_rounds=total_rounds,
            total_simulation_hours=total_hours,
            started_at=datetime.now().isoformat(),
        )

        cls._save_run_state(state)

        # If map memory updating is enabled, create an updater
        if enable_graph_memory_update:
            if not graph_id:
                raise ValueError("Required when enabling map memory update graph_id")

            try:
                ZepGraphMemoryManager.create_updater(simulation_id, graph_id)
                cls._graph_memory_enabled[simulation_id] = True
                logger.info(
                    f"Map memory update enabled: simulation_id={simulation_id}, graph_id={graph_id}"
                )
            except Exception as e:
                logger.error(f"Failed to create map memory updater: {e}")
                cls._graph_memory_enabled[simulation_id] = False
        else:
            cls._graph_memory_enabled[simulation_id] = False

        # Determine which script to run (the script is located in backend/scripts/ Table of contents)
        if platform == "twitter":
            script_name = "run_twitter_simulation.py"
            state.twitter_running = True
        elif platform == "reddit":
            script_name = "run_reddit_simulation.py"
            state.reddit_running = True
        else:
            script_name = "run_parallel_simulation.py"
            state.twitter_running = True
            state.reddit_running = True

        # Verify script name to prevent command injection / unexpected script execution
        allowed_scripts = [
            "run_twitter_simulation.py",
            "run_reddit_simulation.py",
            "run_parallel_simulation.py",
            "action_logger.py",
        ]
        if script_name not in allowed_scripts:
            raise ValueError(f"Invalid script name: {script_name}")

        script_path = os.path.join(cls.SCRIPTS_DIR, script_name)

        if not os.path.exists(script_path):
            raise ValueError(f"Script does not exist: {script_path}")

        # Create action queue
        action_queue = Queue()
        cls._action_queues[simulation_id] = action_queue

        # Start simulation process
        try:
            # Build run command, use full path
            # New log structure:
            #   twitter/actions.jsonl - Twitter action log
            #   reddit/actions.jsonl  - Reddit action log
            #   simulation.log        - Main process log

            cmd = [
                sys.executable,  # Pythoninterpreter
                script_path,
                "--config",
                config_path,  # Use full configuration file path
            ]

            # If the maximum number of rounds is specified, add to the command line arguments
            if max_rounds is not None and max_rounds > 0:
                cmd.extend(["--max-rounds", str(max_rounds)])

            # Create a master log file to avoid stdout/stderr Pipe buffer full causing process blocking
            main_log_path = os.path.join(sim_dir, "simulation.log")
            main_log_file = open(main_log_path, "w", encoding="utf-8")

            # Set the child process environment variables to ensure Windows Use on UTF-8 coding
            # This can fix third-party libraries like OASIS) The problem of not specifying encoding when reading files
            env = os.environ.copy()
            env["PYTHONUTF8"] = (
                "1"  # Python 3.7+ support, let all open() Used by default UTF-8
            )
            env["PYTHONIOENCODING"] = "utf-8"  # make sure stdout/stderr use UTF-8

            # Set the working directory to the simulation directory (database and other files will be generated here)
            # use start_new_session=True Create a new process group and ensure that it can pass os.killpg Kill all child processes
            process = subprocess.Popen(
                cmd,
                cwd=sim_dir,
                stdout=main_log_file,
                stderr=subprocess.STDOUT,  # stderr Also write to the same file
                text=True,
                encoding="utf-8",  # Explicitly specify encoding
                bufsize=1,
                env=env,  # Pass with UTF-8 set environment variables
                start_new_session=True,  # Create a new process group to ensure that all related processes are terminated when the server is shut down
            )

            # Save file handle for later closing
            cls._stdout_files[simulation_id] = main_log_file
            cls._stderr_files[simulation_id] = None  # No more separate stderr

            state.process_pid = process.pid
            state.runner_status = RunnerStatus.RUNNING
            cls._processes[simulation_id] = process
            cls._save_run_state(state)

            # Start monitoring thread
            monitor_thread = threading.Thread(
                target=cls._monitor_simulation, args=(simulation_id,), daemon=True
            )
            monitor_thread.start()
            cls._monitor_threads[simulation_id] = monitor_thread

            logger.info(
                f"Simulation started successfully: {simulation_id}, pid={process.pid}, platform={platform}"
            )

        except Exception as e:
            state.runner_status = RunnerStatus.FAILED
            state.error = str(e)
            cls._save_run_state(state)
            raise

        return state

    @classmethod
    def _monitor_simulation(cls, simulation_id: str):
        """Monitor the simulation process and parse action logs"""
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)

        # New log structure: action logs for different platforms
        twitter_actions_log = os.path.join(sim_dir, "twitter", "actions.jsonl")
        reddit_actions_log = os.path.join(sim_dir, "reddit", "actions.jsonl")

        process = cls._processes.get(simulation_id)
        state = cls.get_run_state(simulation_id)

        if not process or not state:
            return

        twitter_position = 0
        reddit_position = 0

        try:
            while process.poll() is None:  # Process is still running
                # read Twitter action log
                if os.path.exists(twitter_actions_log):
                    twitter_position = cls._read_action_log(
                        twitter_actions_log, twitter_position, state, "twitter"
                    )

                # read Reddit action log
                if os.path.exists(reddit_actions_log):
                    reddit_position = cls._read_action_log(
                        reddit_actions_log, reddit_position, state, "reddit"
                    )

                # update status
                cls._save_run_state(state)
                time.sleep(2)

            # After the process ends, read the log for the last time
            if os.path.exists(twitter_actions_log):
                cls._read_action_log(
                    twitter_actions_log, twitter_position, state, "twitter"
                )
            if os.path.exists(reddit_actions_log):
                cls._read_action_log(
                    reddit_actions_log, reddit_position, state, "reddit"
                )

            # Process ends
            exit_code = process.returncode

            if exit_code == 0:
                state.runner_status = RunnerStatus.COMPLETED
                state.completed_at = datetime.now().isoformat()
                logger.info(f"Simulation completed: {simulation_id}")
            else:
                state.runner_status = RunnerStatus.FAILED
                # Read error messages from the main log file
                main_log_path = os.path.join(sim_dir, "simulation.log")
                error_info = ""
                try:
                    if os.path.exists(main_log_path):
                        with open(main_log_path, "r", encoding="utf-8") as f:
                            error_info = f.read()[-2000:]  # Take the last2000character
                except Exception:
                    pass
                state.error = f"process exit code: {exit_code}, mistake: {error_info}"
                logger.error(f"Simulation failed: {simulation_id}, error={state.error}")

            state.twitter_running = False
            state.reddit_running = False
            cls._save_run_state(state)

        except Exception as e:
            logger.error(f"Monitor thread exceptions: {simulation_id}, error={str(e)}")
            state.runner_status = RunnerStatus.FAILED
            state.error = str(e)
            cls._save_run_state(state)

        finally:
            # Stop map memory updater
            if cls._graph_memory_enabled.get(simulation_id, False):
                try:
                    ZepGraphMemoryManager.stop_updater(simulation_id)
                    logger.info(
                        f"Map memory update stopped: simulation_id={simulation_id}"
                    )
                except Exception as e:
                    logger.error(f"Failed to stop map memory updater: {e}")
                cls._graph_memory_enabled.pop(simulation_id, None)

            # Clean up process resources
            cls._processes.pop(simulation_id, None)
            cls._action_queues.pop(simulation_id, None)

            # Close log file handle
            if simulation_id in cls._stdout_files:
                try:
                    cls._stdout_files[simulation_id].close()
                except Exception:
                    pass
                cls._stdout_files.pop(simulation_id, None)
            if simulation_id in cls._stderr_files and cls._stderr_files[simulation_id]:
                try:
                    cls._stderr_files[simulation_id].close()
                except Exception:
                    pass
                cls._stderr_files.pop(simulation_id, None)

    @classmethod
    def _read_action_log(
        cls, log_path: str, position: int, state: SimulationRunState, platform: str
    ) -> int:
        """
        Read action log file

        Args:
            log_path: Log file path
            position: Last read position
            state: running state object
            platform: Platform name (twitter/reddit)

        Returns:
            new read position
        """
        # Check if map memory update is enabled
        graph_memory_enabled = cls._graph_memory_enabled.get(state.simulation_id, False)
        graph_updater = None
        if graph_memory_enabled:
            graph_updater = ZepGraphMemoryManager.get_updater(state.simulation_id)

        try:
            with open(log_path, "r", encoding="utf-8") as f:
                f.seek(position)
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            action_data = json.loads(line)

                            # Handles entries of event type
                            if "event_type" in action_data:
                                event_type = action_data.get("event_type")

                                # Detection simulation_end event, marking the platform as completed
                                if event_type == "simulation_end":
                                    if platform == "twitter":
                                        state.twitter_completed = True
                                        state.twitter_running = False
                                        logger.info(
                                            f"Twitter Simulation completed: {state.simulation_id}, total_rounds={action_data.get('total_rounds')}, total_actions={action_data.get('total_actions')}"
                                        )
                                    elif platform == "reddit":
                                        state.reddit_completed = True
                                        state.reddit_running = False
                                        logger.info(
                                            f"Reddit Simulation completed: {state.simulation_id}, total_rounds={action_data.get('total_rounds')}, total_actions={action_data.get('total_actions')}"
                                        )

                                    # Check if all enabled platforms have been completed
                                    # If only one platform is running, only check that platform
                                    # If you are running two platforms, you need to complete both
                                    all_completed = cls._check_all_platforms_completed(
                                        state
                                    )
                                    if all_completed:
                                        state.runner_status = RunnerStatus.COMPLETED
                                        state.completed_at = datetime.now().isoformat()
                                        logger.info(
                                            f"All platform simulations completed: {state.simulation_id}"
                                        )

                                # Update round information (from round_end event)
                                elif event_type == "round_end":
                                    round_num = action_data.get("round", 0)
                                    simulated_hours = action_data.get(
                                        "simulated_hours", 0
                                    )

                                    # Update independent rounds and times for each platform
                                    if platform == "twitter":
                                        if round_num > state.twitter_current_round:
                                            state.twitter_current_round = round_num
                                        state.twitter_simulated_hours = simulated_hours
                                    elif platform == "reddit":
                                        if round_num > state.reddit_current_round:
                                            state.reddit_current_round = round_num
                                        state.reddit_simulated_hours = simulated_hours

                                    # The overall round takes the maximum value of the two platforms
                                    if round_num > state.current_round:
                                        state.current_round = round_num
                                    # The overall time is the maximum of the two platforms
                                    state.simulated_hours = max(
                                        state.twitter_simulated_hours,
                                        state.reddit_simulated_hours,
                                    )

                                continue

                            action = AgentAction(
                                round_num=action_data.get("round", 0),
                                timestamp=action_data.get(
                                    "timestamp", datetime.now().isoformat()
                                ),
                                platform=platform,
                                agent_id=action_data.get("agent_id", 0),
                                agent_name=action_data.get("agent_name", ""),
                                action_type=action_data.get("action_type", ""),
                                action_args=action_data.get("action_args", {}),
                                result=action_data.get("result"),
                                success=action_data.get("success", True),
                            )
                            state.add_action(action)

                            # --- Sentiment extraction ---
                            action_args = action_data.get("action_args", {})
                            content = action_args.get("content", "")
                            if content and isinstance(content, str):
                                # Very basic keyword-based sentiment for real-time dashboard purposes
                                positive_words = [
                                    "good",
                                    "great",
                                    "excellent",
                                    "support",
                                    "love",
                                    "agree",
                                    "positive",
                                    "amazing",
                                ]
                                negative_words = [
                                    "bad",
                                    "terrible",
                                    "awful",
                                    "oppose",
                                    "hate",
                                    "disagree",
                                    "negative",
                                    "angry",
                                ]
                                content_lower = content.lower()

                                pos_count = sum(
                                    1 for w in positive_words if w in content_lower
                                )
                                neg_count = sum(
                                    1 for w in negative_words if w in content_lower
                                )

                                score = 0
                                if pos_count > neg_count:
                                    score = 1
                                elif neg_count > pos_count:
                                    score = -1

                                if not hasattr(state, "sentiments"):
                                    state.sentiments = []

                                # Store recent sentiments
                                state.sentiments.append(
                                    {
                                        "round": action_data.get("round", 0),
                                        "score": score,
                                        "timestamp": action_data.get(
                                            "timestamp", datetime.now().isoformat()
                                        ),
                                    }
                                )
                                # Keep only last 100 to avoid memory bloat
                                if len(state.sentiments) > 100:
                                    state.sentiments.pop(0)

                            # Update rounds
                            if (
                                action.round_num
                                and action.round_num > state.current_round
                            ):
                                state.current_round = action.round_num

                            # If map memory updates are enabled, send activity toZep
                            if graph_updater:
                                graph_updater.add_activity_from_dict(
                                    action_data, platform
                                )

                        except json.JSONDecodeError:
                            pass
                return f.tell()
        except Exception as e:
            logger.warning(f"Failed to read action log: {log_path}, error={e}")
            return position

    @classmethod
    def _check_all_platforms_completed(cls, state: SimulationRunState) -> bool:
        """
        Checks that all enabled platforms have completed simulation

        By checking the corresponding actions.jsonl Whether the file exists to determine whether the platform is enabled

        Returns:
            True If all enabled platforms have been completed
        """
        sim_dir = os.path.join(cls.RUN_STATE_DIR, state.simulation_id)
        twitter_log = os.path.join(sim_dir, "twitter", "actions.jsonl")
        reddit_log = os.path.join(sim_dir, "reddit", "actions.jsonl")

        # Check which platforms are enabled (determined by whether the file exists)
        twitter_enabled = os.path.exists(twitter_log)
        reddit_enabled = os.path.exists(reddit_log)

        # Returns if the platform is enabled but not completed False
        if twitter_enabled and not state.twitter_completed:
            return False
        if reddit_enabled and not state.reddit_completed:
            return False

        # At least one platform is enabled and completed
        return twitter_enabled or reddit_enabled

    @classmethod
    def _terminate_process(
        cls, process: subprocess.Popen, simulation_id: str, timeout: int = 10
    ):
        """
        Cross-platform termination of processes and their subprocesses

        Args:
            process: process to terminate
            simulation_id: simulationID(for logging)
            timeout: Timeout to wait for the process to exit (seconds)
        """
        if not is_safe_id(simulation_id):
            return

        if IS_WINDOWS:
            # Windows: use taskkill Command to terminate process tree
            # /F = Forced termination, /T = Terminate process tree (including child processes)
            logger.info(
                f"Terminate process tree (Windows): simulation={simulation_id}, pid={process.pid}"
            )
            try:
                # Try to terminate gracefully first
                subprocess.run(
                    ["taskkill", "/PID", str(process.pid), "/T"],
                    capture_output=True,
                    timeout=5,
                )
                try:
                    process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    # Forced termination
                    logger.warning(
                        f"The process is not responding and is forced to terminate.: {simulation_id}"
                    )
                    subprocess.run(
                        ["taskkill", "/F", "/PID", str(process.pid), "/T"],
                        capture_output=True,
                        timeout=5,
                    )
                    process.wait(timeout=5)
            except Exception as e:
                logger.warning(f"taskkill fail, try terminate: {e}")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        else:
            # Unix: Terminate using process group
            # due to using start_new_session=True, process group ID equal to main process PID
            pgid = os.getpgid(process.pid)
            logger.info(
                f"Terminate process group (Unix): simulation={simulation_id}, pgid={pgid}"
            )

            # Send first SIGTERM to the entire process group
            os.killpg(pgid, signal.SIGTERM)

            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                # If it does not end after the timeout, force sending SIGKILL
                logger.warning(
                    f"Process group not responding SIGTERM, forced termination: {simulation_id}"
                )
                os.killpg(pgid, signal.SIGKILL)
                process.wait(timeout=5)

    @classmethod
    def stop_simulation(cls, simulation_id: str) -> SimulationRunState:
        """Stop simulation"""
        state = cls.get_run_state(simulation_id)
        if not state:
            raise ValueError(f"Simulation does not exist: {simulation_id}")

        if state.runner_status not in [RunnerStatus.RUNNING, RunnerStatus.PAUSED]:
            raise ValueError(
                f"Simulation is not running: {simulation_id}, status={state.runner_status}"
            )

        state.runner_status = RunnerStatus.STOPPING
        cls._save_run_state(state)

        # Terminate process
        process = cls._processes.get(simulation_id)
        if process and process.poll() is None:
            try:
                cls._terminate_process(process, simulation_id)
            except ProcessLookupError:
                # The process no longer exists
                pass
            except Exception as e:
                logger.error(
                    f"Failed to terminate process group: {simulation_id}, error={e}"
                )
                # Fallback to directly terminating the process
                try:
                    process.terminate()
                    process.wait(timeout=5)
                except Exception:
                    process.kill()

        state.runner_status = RunnerStatus.STOPPED
        state.twitter_running = False
        state.reddit_running = False
        state.completed_at = datetime.now().isoformat()
        cls._save_run_state(state)

        # Stop map memory updater
        if cls._graph_memory_enabled.get(simulation_id, False):
            try:
                ZepGraphMemoryManager.stop_updater(simulation_id)
                logger.info(f"Map memory update stopped: simulation_id={simulation_id}")
            except Exception as e:
                logger.error(f"Failed to stop map memory updater: {e}")
            cls._graph_memory_enabled.pop(simulation_id, None)

        logger.info(f"Simulation has stopped: {simulation_id}")
        return state

    @classmethod
    def _read_actions_from_file(
        cls,
        file_path: str,
        default_platform: Optional[str] = None,
        platform_filter: Optional[str] = None,
        agent_id: Optional[int] = None,
        round_num: Optional[int] = None,
    ) -> List[AgentAction]:
        """
        Read actions from a single action file

        Args:
            file_path: Action log file path
            default_platform: Default platform (when action record does not have platform field)
            platform_filter: filtering platform
            agent_id: filter Agent ID
            round_num: filter rounds
        """
        if not os.path.exists(file_path):
            return []

        actions = []

        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)

                    # Skip non-action records (such as simulation_start, round_start, round_end and other events)
                    if "event_type" in data:
                        continue

                    # skip no agent_id records (not Agent action)
                    if "agent_id" not in data:
                        continue

                    # Get the platform: Prioritize the use of records platform, otherwise use the default platform
                    record_platform = data.get("platform") or default_platform or ""

                    # filter
                    if platform_filter and record_platform != platform_filter:
                        continue
                    if agent_id is not None and data.get("agent_id") != agent_id:
                        continue
                    if round_num is not None and data.get("round") != round_num:
                        continue

                    actions.append(
                        AgentAction(
                            round_num=data.get("round", 0),
                            timestamp=data.get("timestamp", ""),
                            platform=record_platform,
                            agent_id=data.get("agent_id", 0),
                            agent_name=data.get("agent_name", ""),
                            action_type=data.get("action_type", ""),
                            action_args=data.get("action_args", {}),
                            result=data.get("result"),
                            success=data.get("success", True),
                        )
                    )

                except json.JSONDecodeError:
                    continue

        return actions

    @classmethod
    @profile_time
    def get_all_actions(
        cls,
        simulation_id: str,
        platform: Optional[str] = None,
        agent_id: Optional[int] = None,
        round_num: Optional[int] = None,
    ) -> List[AgentAction]:
        """
        Get complete action history for all platforms (no paging restrictions)

        Args:
            simulation_id: simulationID
            platform: filter platform (twitter/reddit
            agent_id: filterAgent
            round_num: filter rounds

        Returns:
            Complete list of actions (sorted by timestamp, newest first)
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        actions = []

        twitter_actions_log = os.path.join(sim_dir, "twitter", "actions.jsonl")
        reddit_actions_log = os.path.join(sim_dir, "reddit", "actions.jsonl")

        twitter_future = None
        reddit_future = None

        with ThreadPoolExecutor(max_workers=2) as executor:
            if not platform or platform == "twitter":
                twitter_future = executor.submit(
                    cls._read_actions_from_file,
                    twitter_actions_log,
                    default_platform="twitter",
                    platform_filter=platform,
                    agent_id=agent_id,
                    round_num=round_num,
                )
            if not platform or platform == "reddit":
                reddit_future = executor.submit(
                    cls._read_actions_from_file,
                    reddit_actions_log,
                    default_platform="reddit",
                    platform_filter=platform,
                    agent_id=agent_id,
                    round_num=round_num,
                )

        if twitter_future:
            actions.extend(twitter_future.result())
        if reddit_future:
            actions.extend(reddit_future.result())

        # If the subplatform file does not exist, try to read the old single file format
        if not actions:
            actions_log = os.path.join(sim_dir, "actions.jsonl")
            actions = cls._read_actions_from_file(
                actions_log,
                default_platform=None,  # The old format file should have platform Field
                platform_filter=platform,
                agent_id=agent_id,
                round_num=round_num,
            )

        # Sort by timestamp (newest first)
        actions.sort(key=lambda x: x.timestamp, reverse=True)

        return actions

    @classmethod
    @profile_time
    def get_actions(
        cls,
        simulation_id: str,
        limit: int = 100,
        offset: int = 0,
        platform: Optional[str] = None,
        agent_id: Optional[int] = None,
        round_num: Optional[int] = None,
    ) -> List[AgentAction]:
        """
        Get action history (with paging)

        Args:
            simulation_id: simulationID
            limit: Return quantity limit
            offset: offset
            platform: filtering platform
            agent_id: filterAgent
            round_num: filter rounds

        Returns:
            action list
        """
        actions = cls.get_all_actions(
            simulation_id=simulation_id,
            platform=platform,
            agent_id=agent_id,
            round_num=round_num,
        )

        # Pagination
        return actions[offset : offset + limit]

    @classmethod
    @profile_time
    def get_timeline(
        cls, simulation_id: str, start_round: int = 0, end_round: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Get simulation timeline (summarized by rounds)

        Args:
            simulation_id: simulationID
            start_round: starting round
            end_round: end round

        Returns:
            Summary information for each round
        """
        actions = cls.get_actions(simulation_id, limit=10000)

        # Group by round
        rounds: Dict[int, Dict[str, Any]] = {}

        for action in actions:
            round_num = action.round_num

            if round_num < start_round:
                continue
            if end_round is not None and round_num > end_round:
                continue

            if round_num not in rounds:
                rounds[round_num] = {
                    "round_num": round_num,
                    "twitter_actions": 0,
                    "reddit_actions": 0,
                    "active_agents": set(),
                    "action_types": {},
                    "first_action_time": action.timestamp,
                    "last_action_time": action.timestamp,
                }

            r = rounds[round_num]

            if action.platform == "twitter":
                r["twitter_actions"] += 1
            else:
                r["reddit_actions"] += 1

            r["active_agents"].add(action.agent_id)
            r["action_types"][action.action_type] = (
                r["action_types"].get(action.action_type, 0) + 1
            )
            r["last_action_time"] = action.timestamp

        # Convert to list
        result = []
        for round_num in sorted(rounds.keys()):
            r = rounds[round_num]
            result.append(
                {
                    "round_num": round_num,
                    "twitter_actions": r["twitter_actions"],
                    "reddit_actions": r["reddit_actions"],
                    "total_actions": r["twitter_actions"] + r["reddit_actions"],
                    "active_agents_count": len(r["active_agents"]),
                    "active_agents": list(r["active_agents"]),
                    "action_types": r["action_types"],
                    "first_action_time": r["first_action_time"],
                    "last_action_time": r["last_action_time"],
                }
            )

        return result

    @classmethod
    @profile_time
    def get_agent_stats(cls, simulation_id: str) -> List[Dict[str, Any]]:
        """
        Get eachAgentStatistics

        Returns:
            AgentStatistics list
        """
        actions = cls.get_actions(simulation_id, limit=10000)

        agent_stats: Dict[int, Dict[str, Any]] = {}

        for action in actions:
            agent_id = action.agent_id

            if agent_id not in agent_stats:
                agent_stats[agent_id] = {
                    "agent_id": agent_id,
                    "agent_name": action.agent_name,
                    "total_actions": 0,
                    "twitter_actions": 0,
                    "reddit_actions": 0,
                    "action_types": {},
                    "first_action_time": action.timestamp,
                    "last_action_time": action.timestamp,
                }

            stats = agent_stats[agent_id]
            stats["total_actions"] += 1

            if action.platform == "twitter":
                stats["twitter_actions"] += 1
            else:
                stats["reddit_actions"] += 1

            stats["action_types"][action.action_type] = (
                stats["action_types"].get(action.action_type, 0) + 1
            )
            stats["last_action_time"] = action.timestamp

        # Sort by total number of actions
        result = sorted(
            agent_stats.values(), key=lambda x: x["total_actions"], reverse=True
        )

        return result

    @classmethod
    def cleanup_simulation_logs(cls, simulation_id: str) -> Dict[str, Any]:
        """
        Clean the simulation's run log (used to force a restart of the simulation)

        The following files will be deleted:
        - run_state.json
        - twitter/actions.jsonl
        - reddit/actions.jsonl
        - simulation.log
        - stdout.log / stderr.log
        - twitter_simulation.db(simulated database)
        - reddit_simulation.db(simulated database)
        - env_status.json(environmental status)

        NOTE: Profiles will not be deleted (simulation_config.json)and profile document

        Args:
            simulation_id: simulationID

        Returns:
            Clean result information
        """

        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)

        if not os.path.exists(sim_dir):
            return {
                "success": True,
                "message": "The simulation directory does not exist and does not need to be cleaned",
            }

        cleaned_files = []
        errors = []

        # List of files to delete (including database files)
        files_to_delete = [
            "run_state.json",
            "simulation.log",
            "stdout.log",
            "stderr.log",
            "twitter_simulation.db",  # Twitter Platform database
            "reddit_simulation.db",  # Reddit Platform database
            "env_status.json",  # environment status file
        ]

        # List of directories to delete (including action logs)
        dirs_to_clean = ["twitter", "reddit"]

        # Delete files
        for filename in files_to_delete:
            file_path = os.path.join(sim_dir, filename)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    cleaned_files.append(filename)
                except Exception as e:
                    errors.append(f"delete {filename} fail: {str(e)}")

        # Clean action logs in the platform directory
        for dir_name in dirs_to_clean:
            dir_path = os.path.join(sim_dir, dir_name)
            if os.path.exists(dir_path):
                actions_file = os.path.join(dir_path, "actions.jsonl")
                if os.path.exists(actions_file):
                    try:
                        os.remove(actions_file)
                        cleaned_files.append(f"{dir_name}/actions.jsonl")
                    except Exception as e:
                        errors.append(f"delete {dir_name}/actions.jsonl fail: {str(e)}")

        # Clean up running status in memory
        if simulation_id in cls._run_states:
            del cls._run_states[simulation_id]

        logger.info(
            f"Cleaning simulation log completed: {simulation_id}, Delete files: {cleaned_files}"
        )

        return {
            "success": len(errors) == 0,
            "cleaned_files": cleaned_files,
            "errors": errors if errors else None,
        }

    # Sign to prevent repeated cleaning
    _cleanup_done = False

    @classmethod
    def cleanup_all_simulations(cls):
        """
        Clean up all running simulation processes

        Called when the server is shut down, ensuring all child processes are killed
        """
        # Prevent repeated cleaning
        if cls._cleanup_done:
            return
        cls._cleanup_done = True

        # Check whether there is content that needs to be cleaned up (to avoid empty processes printing useless logs)
        has_processes = bool(cls._processes)
        has_updaters = bool(cls._graph_memory_enabled)

        if not has_processes and not has_updaters:
            return  # There is nothing to clean up, return silently

        logger.info("Cleaning up all simulation processes...")

        # First stop all map memory updaters (stop_all Logs will be printed internally)
        try:
            ZepGraphMemoryManager.stop_all()
        except Exception as e:
            logger.error(f"Failed to stop map memory updater: {e}")
        cls._graph_memory_enabled.clear()

        # Copy dictionary to avoid modification while iterating
        processes = list(cls._processes.items())

        for simulation_id, process in processes:
            try:
                if process.poll() is None:  # Process is still running
                    logger.info(
                        f"Terminate simulation process: {simulation_id}, pid={process.pid}"
                    )

                    try:
                        # Use cross-platform process termination methods
                        cls._terminate_process(process, simulation_id, timeout=5)
                    except (ProcessLookupError, OSError):
                        # The process may no longer exist, try to terminate it directly
                        try:
                            process.terminate()
                            process.wait(timeout=3)
                        except Exception:
                            process.kill()

                    # renew run_state.json
                    state = cls.get_run_state(simulation_id)
                    if state:
                        state.runner_status = RunnerStatus.STOPPED
                        state.twitter_running = False
                        state.reddit_running = False
                        state.completed_at = datetime.now().isoformat()
                        state.error = (
                            "The server is shut down and the simulation is terminated"
                        )
                        cls._save_run_state(state)

                    # Update simultaneously state.json, set the status to stopped
                    try:
                        if not is_safe_id(simulation_id):
                            raise ValueError(
                                f"Invalid simulation_id format: {simulation_id}"
                            )
                        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
                        state_file = os.path.join(sim_dir, "state.json")
                        logger.info(f"try to update state.json: {state_file}")
                        if os.path.exists(state_file):
                            with open(state_file, "r", encoding="utf-8") as f:
                                state_data = json.load(f)
                            state_data["status"] = "stopped"
                            state_data["updated_at"] = datetime.now().isoformat()
                            with open(state_file, "w", encoding="utf-8") as f:
                                json.dump(state_data, f, indent=2, ensure_ascii=False)
                            logger.info(
                                f"updated state.json The status is stopped: {simulation_id}"
                            )
                        else:
                            logger.warning(f"state.json does not exist: {state_file}")
                    except Exception as state_err:
                        logger.warning(
                            f"renew state.json fail: {simulation_id}, error={state_err}"
                        )

            except Exception as e:
                logger.error(f"Cleanup process failed: {simulation_id}, error={e}")

        # Clean up file handle
        for simulation_id, file_handle in list(cls._stdout_files.items()):
            try:
                if file_handle:
                    file_handle.close()
            except Exception:
                pass
        cls._stdout_files.clear()

        for simulation_id, file_handle in list(cls._stderr_files.items()):
            try:
                if file_handle:
                    file_handle.close()
            except Exception:
                pass
        cls._stderr_files.clear()

        # Clean up state in memory
        cls._processes.clear()
        cls._action_queues.clear()

        logger.info("Simulation process cleanup completed")

    @classmethod
    def register_cleanup(cls):
        """
        Register cleaning function

        exist Flask Called when the application starts to ensure that all simulation processes are cleaned up when the server is shut down
        """
        global _cleanup_registered

        if _cleanup_registered:
            return

        # Flask debug mode, only in reloader Register cleaning in the child process (the process that actually runs the application)
        # WERKZEUG_RUN_MAIN=true means yes reloader child process
        # if not debug mode, there is no such environment variable and it also needs to be registered.
        is_reloader_process = os.environ.get("WERKZEUG_RUN_MAIN") == "true"
        is_debug_mode = (
            os.environ.get("FLASK_DEBUG") == "1"
            or os.environ.get("WERKZEUG_RUN_MAIN") is not None
        )

        # exist debug mode, only in reloader Registered in child process; not debug Always register in mode
        if is_debug_mode and not is_reloader_process:
            _cleanup_registered = True  # Flag is registered, preventing the child process from trying again
            return

        # Save the original signal handler
        original_sigint = signal.getsignal(signal.SIGINT)
        original_sigterm = signal.getsignal(signal.SIGTERM)
        # SIGHUP only in Unix system exists (macOS/LinuxWindows No
        original_sighup = None
        has_sighup = hasattr(signal, "SIGHUP")
        if has_sighup:
            original_sighup = signal.getsignal(signal.SIGHUP)

        def cleanup_handler(signum=None, frame=None):
            """Signal processor: clean up the simulation process first, then call the original processor"""
            # Only print logs when there are processes that need to be cleaned up
            if cls._processes or cls._graph_memory_enabled:
                logger.info(f"signal received {signum}, start cleaning...")
            cls.cleanup_all_simulations()

            # Call the original signal handler and let Flask Exit normally
            if signum == signal.SIGINT and callable(original_sigint):
                original_sigint(signum, frame)
            elif signum == signal.SIGTERM and callable(original_sigterm):
                original_sigterm(signum, frame)
            elif has_sighup and signum == signal.SIGHUP:
                # SIGHUP: Sent when the terminal is closed
                if callable(original_sighup):
                    original_sighup(signum, frame)
                else:
                    # Default behavior: exit normally
                    sys.exit(0)
            else:
                # If the original processor is not callable (e.g. SIG_DFL), the default behavior is used
                raise KeyboardInterrupt

        # register atexit Processor (as backup)
        atexit.register(cls.cleanup_all_simulations)

        # Register signal handler (only in main thread)
        try:
            # SIGTERM: kill Command default signal
            signal.signal(signal.SIGTERM, cleanup_handler)
            # SIGINT: Ctrl+C
            signal.signal(signal.SIGINT, cleanup_handler)
            # SIGHUP: Terminal closed (only Unix system)
            if has_sighup:
                signal.signal(signal.SIGHUP, cleanup_handler)
        except ValueError:
            # Not in the main thread, you can only use atexit
            logger.warning(
                "Unable to register signal handler (not on main thread), just use atexit"
            )

        _cleanup_registered = True

    @classmethod
    def get_running_simulations(cls) -> List[str]:
        """
        Get all running simulationsIDlist
        """
        running = []
        for sim_id, process in cls._processes.items():
            if process.poll() is None:
                running.append(sim_id)
        return running

    # ============== Interview Function ==============

    @classmethod
    def check_env_alive(cls, simulation_id: str) -> bool:
        """
        Check if the simulated environment is alive (can receiveInterviewOrder)

        Args:
            simulation_id: simulationID

        Returns:
            True Indicates the survival of the environment,False Indicates that the environment is closed
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        if not os.path.exists(sim_dir):
            return False

        ipc_client = SimulationIPCClient(sim_dir)
        return ipc_client.check_env_alive()

    @classmethod
    def get_env_status_detail(cls, simulation_id: str) -> Dict[str, Any]:
        """
        Get detailed status information of the simulation environment

        Args:
            simulation_id: simulationID

        Returns:
            Dictionary of status details, including status, twitter_available, reddit_available, timestamp
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        status_file = os.path.join(sim_dir, "env_status.json")

        default_status = {
            "status": "stopped",
            "twitter_available": False,
            "reddit_available": False,
            "timestamp": None,
        }

        if not os.path.exists(status_file):
            return default_status

        try:
            with open(status_file, "r", encoding="utf-8") as f:
                status = json.load(f)
            return {
                "status": status.get("status", "stopped"),
                "twitter_available": status.get("twitter_available", False),
                "reddit_available": status.get("reddit_available", False),
                "timestamp": status.get("timestamp"),
            }
        except (json.JSONDecodeError, OSError):
            return default_status

    @classmethod
    def inject_event(
        cls,
        simulation_id: str,
        content: str,
        platform: str = None,
        timeout: float = 30.0,
    ) -> Dict[str, Any]:
        """
        Inject a global event into the simulation
        """
        if not is_safe_id(simulation_id):
            return {"error": "Invalid simulation ID"}

        # Check if environment is alive
        if not cls.check_env_alive(simulation_id):
            return {"error": "Simulation environment is not running or not responding"}

        try:
            ipc_client = SimulationIPCClient(simulation_id)
            response = ipc_client.send_inject_event(
                event_content=content, platform=platform, timeout=timeout
            )

            if response.status == "completed":
                return {"success": True, "result": response.result}
            else:
                return {
                    "error": f"Failed to inject event: {response.error or 'Unknown error'}"
                }

        except Exception as e:
            logger.error(
                f"Error injecting event for simulation {simulation_id}: {str(e)}"
            )
            return {"error": f"Exception occurred: {str(e)}"}

    @classmethod
    def hive_mind_poll(
        cls,
        simulation_id: str,
        question: str,
        platform: str = None,
        timeout: float = 120.0,
    ) -> Dict[str, Any]:
        """
        Trigger a Hive-Mind Consensus Poll
        """
        if not is_safe_id(simulation_id):
            return {"error": "Invalid simulation ID"}

        if not cls.check_env_alive(simulation_id):
            return {"error": "Simulation environment is not running or not responding"}

        try:
            ipc_client = SimulationIPCClient(simulation_id)
            response = ipc_client.send_poll(
                question=question, platform=platform, timeout=timeout
            )

            if response.status == "completed":
                return {"success": True, "result": response.result}
            else:
                return {"error": f"Poll failed: {response.error or 'Unknown error'}"}

        except Exception as e:
            logger.error(
                f"Error executing poll for simulation {simulation_id}: {str(e)}"
            )
            return {"error": f"Exception occurred: {str(e)}"}

    @classmethod
    def interview_agent(
        cls,
        simulation_id: str,
        agent_id: int,
        prompt: str,
        platform: str = None,
        timeout: float = 60.0,
    ) -> Dict[str, Any]:
        """
        Interview a singleAgent

        Args:
            simulation_id: simulationID
            agent_id: Agent ID
            prompt: interview questions
            platform: Specify platform (optional)
                - "twitter": Interview onlyTwitterplatform
                - "reddit": Interview onlyRedditplatform
                - None: During dual-platform simulation, interview two platforms at the same time and return the integrated results.
            timeout: Timeout (seconds)

        Returns:
            Dictionary of interview results

        Raises:
            ValueError: The simulation does not exist or the environment is not running
            TimeoutError: Timeout waiting for response
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        if not os.path.exists(sim_dir):
            raise ValueError(f"Simulation does not exist: {simulation_id}")

        ipc_client = SimulationIPCClient(sim_dir)

        if not ipc_client.check_env_alive():
            raise ValueError(
                f"The simulation environment is not running or has been closed and cannot be executed.Interview: {simulation_id}"
            )

        logger.info(
            f"sendInterviewOrder: simulation_id={simulation_id}, agent_id={agent_id}, platform={platform}"
        )

        response = ipc_client.send_interview(
            agent_id=agent_id, prompt=prompt, platform=platform, timeout=timeout
        )

        if response.status.value == "completed":
            return {
                "success": True,
                "agent_id": agent_id,
                "prompt": prompt,
                "result": response.result,
                "timestamp": response.timestamp,
            }
        else:
            return {
                "success": False,
                "agent_id": agent_id,
                "prompt": prompt,
                "error": response.error,
                "timestamp": response.timestamp,
            }

    @classmethod
    def interview_agents_batch(
        cls,
        simulation_id: str,
        interviews: List[Dict[str, Any]],
        platform: str = None,
        timeout: float = 120.0,
    ) -> Dict[str, Any]:
        """
        Interview multiple batchesAgent

        Args:
            simulation_id: simulationID
            interviews: List of interviews, each element contains {"agent_id": int, "prompt": str, "platform": str(Optional)}
            platform: Default platform (optional, will be used for each interview itemplatformcover)
                - "twitter": Interview only by defaultTwitterplatform
                - "reddit": Interview only by defaultRedditplatform
                - None: When simulating dual platforms, eachAgentInterview on two platforms at the same time
            timeout: Timeout (seconds)

        Returns:
            Batch interview result dictionary

        Raises:
            ValueError: The simulation does not exist or the environment is not running
            TimeoutError: Timeout waiting for response
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        if not os.path.exists(sim_dir):
            raise ValueError(f"Simulation does not exist: {simulation_id}")

        ipc_client = SimulationIPCClient(sim_dir)

        if not ipc_client.check_env_alive():
            raise ValueError(
                f"The simulation environment is not running or has been closed and cannot be executed.Interview: {simulation_id}"
            )

        logger.info(
            f"Send bulkInterviewOrder: simulation_id={simulation_id}, count={len(interviews)}, platform={platform}"
        )

        response = ipc_client.send_batch_interview(
            interviews=interviews, platform=platform, timeout=timeout
        )

        if response.status.value == "completed":
            return {
                "success": True,
                "interviews_count": len(interviews),
                "result": response.result,
                "timestamp": response.timestamp,
            }
        else:
            return {
                "success": False,
                "interviews_count": len(interviews),
                "error": response.error,
                "timestamp": response.timestamp,
            }

    @classmethod
    def interview_all_agents(
        cls,
        simulation_id: str,
        prompt: str,
        platform: str = None,
        timeout: float = 180.0,
    ) -> Dict[str, Any]:
        """
        Interview allAgent(Global interview)

        Use the same questions to interview all in the simulationAgent

        Args:
            simulation_id: simulationID
            prompt: Interview questions (allAgentusing the same question)
            platform: Specify platform (optional)
                - "twitter": Interview onlyTwitterplatform
                - "reddit": Interview onlyRedditplatform
                - None: When simulating dual platforms, eachAgentInterview on two platforms at the same time
            timeout: Timeout (seconds)

        Returns:
            Global interview results dictionary
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        if not os.path.exists(sim_dir):
            raise ValueError(f"Simulation does not exist: {simulation_id}")

        # Get all from configuration fileAgentinformation
        config_path = os.path.join(sim_dir, "simulation_config.json")
        if not os.path.exists(config_path):
            raise ValueError(
                f"Impersonation configuration does not exist: {simulation_id}"
            )

        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        agent_configs = config.get("agent_configs", [])
        if not agent_configs:
            raise ValueError(
                f"Not available in simulation configurationAgent: {simulation_id}"
            )

        # Build batch interview list
        interviews = []
        for agent_config in agent_configs:
            agent_id = agent_config.get("agent_id")
            if agent_id is not None:
                interviews.append({"agent_id": agent_id, "prompt": prompt})

        logger.info(
            f"Send globalInterviewOrder: simulation_id={simulation_id}, agent_count={len(interviews)}, platform={platform}"
        )

        return cls.interview_agents_batch(
            simulation_id=simulation_id,
            interviews=interviews,
            platform=platform,
            timeout=timeout,
        )

    @classmethod
    def close_simulation_env(
        cls, simulation_id: str, timeout: float = 30.0
    ) -> Dict[str, Any]:
        """
        Close the simulation environment (instead of stopping the simulation process)

        Send a shutdown environment command to the simulation to gracefully exit the waiting command mode

        Args:
            simulation_id: simulationID
            timeout: Timeout (seconds)

        Returns:
            Operation result dictionary
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)
        if not os.path.exists(sim_dir):
            raise ValueError(f"Simulation does not exist: {simulation_id}")

        ipc_client = SimulationIPCClient(sim_dir)

        if not ipc_client.check_env_alive():
            return {"success": True, "message": "The environment is closed"}

        logger.info(f"Send a shutdown command: simulation_id={simulation_id}")

        try:
            response = ipc_client.send_close_env(timeout=timeout)

            return {
                "success": response.status.value == "completed",
                "message": "Environment shutdown command sent",
                "result": response.result,
                "timestamp": response.timestamp,
            }
        except TimeoutError:
            # The timeout may be because the environment is shutting down
            return {
                "success": True,
                "message": "Environment shutdown command sent (timeout waiting for response, environment may be shutting down)",
            }

    @classmethod
    def _get_interview_history_from_db(
        cls,
        db_path: str,
        platform_name: str,
        agent_id: Optional[int] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get from a single databaseInterviewhistory"""

        if not os.path.exists(db_path):
            return []

        results = []
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            if agent_id is not None:
                # Security: Parameterized query is already used here
                cursor.execute(
                    """
                    SELECT user_id, info, created_at
                    FROM trace
                    WHERE action = 'interview' AND user_id = ?
                    ORDER BY created_at DESC
                    LIMIT ?
                """,
                    (agent_id, limit),
                )
            else:
                cursor.execute(
                    """
                    SELECT user_id, info, created_at
                    FROM trace
                    WHERE action = 'interview'
                    ORDER BY created_at DESC
                    LIMIT ?
                """,
                    (limit,),
                )

            for user_id, info_json, created_at in cursor.fetchall():
                try:
                    info = json.loads(info_json) if info_json else {}
                except json.JSONDecodeError:
                    info = {"raw": info_json}

                results.append(
                    {
                        "agent_id": user_id,
                        "response": info.get("response", info),
                        "prompt": info.get("prompt", ""),
                        "timestamp": created_at,
                        "platform": platform_name,
                    }
                )
        except Exception as e:
            logger.error(f"readInterviewhistorical failure ({platform_name}): {e}")
        finally:
            if "conn" in locals() and conn:
                conn.close()

    @classmethod
    def get_interview_history(
        cls,
        simulation_id: str,
        platform: str = None,
        agent_id: str = None,
        limit: int = 100,
    ):
        """
        getInterviewHistory (read from database)

        Args:
            simulation_id: simulationID
            platform: platform type (reddit/twitter/None
                - "reddit": only getRedditPlatform history
                - "twitter": only getTwitterPlatform history
                - None: Get all history for both platforms
            agent_id: designationAgent ID(optional, only get theAgenthistory)
            limit: Return quantity limit per platform

        Returns:
            InterviewHistory list
        """
        if not is_safe_id(simulation_id):
            raise ValueError(f"Invalid simulation_id format: {simulation_id}")
        sim_dir = os.path.join(cls.RUN_STATE_DIR, simulation_id)

        results = []

        # Determine the platform you want to query
        if platform in ("reddit", "twitter"):
            platforms = [platform]
        else:
            # Not specifiedplatformWhen querying two platforms
            platforms = ["twitter", "reddit"]

        for p in platforms:
            db_path = os.path.join(sim_dir, f"{p}_simulation.db")
            platform_results = cls._get_interview_history_from_db(
                db_path=db_path, platform_name=p, agent_id=agent_id, limit=limit
            )
            results.extend(platform_results)

        # Sort by time descending
        results.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

        # If multiple platforms are queried, limit the total number
        if len(platforms) > 1 and len(results) > limit:
            results = results[:limit]

        return results
        return results
