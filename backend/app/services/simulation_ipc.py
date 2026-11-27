# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

from ..utils.security import is_safe_id  # noqa: E402

"""
simulationIPCCommunication module
used forFlaskInter-process communication between backend and simulation script

Implement simple commands through the file system/Response mode:
1. FlaskWrite command to commands/ Table of contents
2. The simulation script polls the command directory, executes the command and writes the response to responses/ Table of contents
3. FlaskPoll the response directory for results
"""

import os  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
import uuid  # noqa: E402
from typing import Dict, Any, Optional, List  # noqa: E402
from dataclasses import dataclass, field  # noqa: E402
from datetime import datetime  # noqa: E402
from enum import Enum  # noqa: E402

from ..utils.logger import get_logger  # noqa: E402

logger = get_logger("hivemind.simulation_ipc")


class CommandType(str, Enum):
    """Command type"""

    INTERVIEW = "interview"  # singleAgentinterview
    BATCH_INTERVIEW = "batch_interview"  # batch interviews
    INJECT_EVENT = "inject_event"  # Inject a global event
    POLL = "poll"  # Hive-Mind Poll
    CLOSE_ENV = "close_env"  # Close environment
    UPDATE_GLOBAL_PARAM = "update_global_param"  # God mode param update


class CommandStatus(str, Enum):
    """command status"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class IPCCommand:
    """IPCOrder"""

    command_id: str
    command_type: CommandType
    args: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "command_id": self.command_id,
            "command_type": self.command_type.value,
            "args": self.args,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "IPCCommand":
        return cls(
            command_id=data["command_id"],
            command_type=CommandType(data["command_type"]),
            args=data.get("args", {}),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )


@dataclass
class IPCResponse:
    """IPCresponse"""

    command_id: str
    status: CommandStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "command_id": self.command_id,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "IPCResponse":
        return cls(
            command_id=data["command_id"],
            status=CommandStatus(data["status"]),
            result=data.get("result"),
            error=data.get("error"),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )


class SimulationIPCClient:
    """
    simulationIPCclient(Flaskend use)

    Used to send commands to the simulation process and wait for the response
    """

    def __init__(self, simulation_dir: str):
        """
        initializationIPCclient

        Args:
            simulation_dir: Simulation data directory
        """
        self.simulation_dir = simulation_dir
        self.commands_dir = os.path.join(simulation_dir, "ipc_commands")
        self.responses_dir = os.path.join(simulation_dir, "ipc_responses")

        # Make sure the directory exists
        os.makedirs(self.commands_dir, exist_ok=True)
        os.makedirs(self.responses_dir, exist_ok=True)

    def send_command(
        self,
        command_type: CommandType,
        args: Dict[str, Any],
        timeout: float = 60.0,
        poll_interval: float = 0.5,
    ) -> IPCResponse:
        """
        Send command and wait for response

        Args:
            command_type: Command type
            args: Command parameters
            timeout: Timeout (seconds)
            poll_interval: Polling interval (seconds)

        Returns:
            IPCResponse

        Raises:
            TimeoutError: Timeout waiting for response
        """
        command_id = str(uuid.uuid4())
        command = IPCCommand(
            command_id=command_id, command_type=command_type, args=args
        )

        # Write command file
        command_file = os.path.join(self.commands_dir, f"{command_id}.json")
        with open(command_file, "w", encoding="utf-8") as f:
            json.dump(command.to_dict(), f, ensure_ascii=False, indent=2)

        logger.info(f"sendIPCOrder: {command_type.value}, command_id={command_id}")

        # Waiting for response
        response_file = os.path.join(self.responses_dir, f"{command_id}.json")
        start_time = time.time()

        while time.time() - start_time < timeout:
            if os.path.exists(response_file):
                try:
                    with open(response_file, "r", encoding="utf-8") as f:
                        response_data = json.load(f)
                    response = IPCResponse.from_dict(response_data)

                    # Clean command and response files
                    try:
                        os.remove(command_file)
                        os.remove(response_file)
                    except OSError:
                        pass

                    logger.info(
                        f"receiveIPCresponse: command_id={command_id}, status={response.status.value}"
                    )
                    return response
                except (json.JSONDecodeError, KeyError) as e:
                    logger.warning(f"Failed to parse response: {e}")

            time.sleep(poll_interval)

        # time out
        logger.error(f"waitIPCResponse timeout: command_id={command_id}")

        # Clean command file
        try:
            os.remove(command_file)
        except OSError:
            pass

        raise TimeoutError(f"Timeout waiting for command response ({timeout}Second)")

    def send_interview(
        self, agent_id: int, prompt: str, platform: str = None, timeout: float = 60.0
    ) -> IPCResponse:
        """
        Send a singleAgentinterview order

        Args:
            agent_id: Agent ID
            prompt: interview questions
            platform: Specify platform (optional)
                - "twitter": Interview onlyTwitterplatform
                - "reddit": Interview onlyRedditplatform
                - None: During the dual-platform simulation, interview both platforms at the same time, and during the single-platform simulation, interview the platform.
            timeout: timeout

        Returns:
            IPCResponseresultField contains interview results
        """
        args = {"agent_id": agent_id, "prompt": prompt}
        if platform:
            args["platform"] = platform

        return self.send_command(
            command_type=CommandType.INTERVIEW, args=args, timeout=timeout
        )

    def send_batch_interview(
        self,
        interviews: List[Dict[str, Any]],
        platform: str = None,
        timeout: float = 120.0,
    ) -> IPCResponse:
        """
        Send batch interview commands

        Args:
            interviews: List of interviews, each element contains {"agent_id": int, "prompt": str, "platform": str(Optional)}
            platform: Default platform (optional, will be used for each interview itemplatformcover)
                - "twitter": Interview only by defaultTwitterplatform
                - "reddit": Interview only by defaultRedditplatform
                - None: When simulating dual platforms, eachAgentInterview on two platforms at the same time
            timeout: timeout

        Returns:
            IPCResponseresultField contains all interview results
        """
        args = {"interviews": interviews}
        if platform:
            args["platform"] = platform

        return self.send_command(
            command_type=CommandType.BATCH_INTERVIEW, args=args, timeout=timeout
        )

    def send_inject_event(
        self, event_content: str, platform: str = None, timeout: float = 30.0
    ) -> IPCResponse:
        """
        Send command to inject a global event
        """
        args = {"content": event_content}
        if platform:
            args["platform"] = platform

        return self.send_command(
            command_type=CommandType.INJECT_EVENT, args=args, timeout=timeout
        )

    def send_poll(
        self, question: str, platform: str = None, timeout: float = 120.0
    ) -> IPCResponse:
        """
        Send command to trigger a Hive-Mind Consensus Poll
        """
        args = {"question": question}
        if platform:
            args["platform"] = platform

        return self.send_command(
            command_type=CommandType.POLL, args=args, timeout=timeout
        )

    def send_close_env(self, timeout: float = 30.0) -> IPCResponse:
        """
        Send a shutdown command

        Args:
            timeout: timeout

        Returns:
            IPCResponse
        """
        return self.send_command(
            command_type=CommandType.CLOSE_ENV, args={}, timeout=timeout
        )

    def send_update_global_param(
        self, params: Dict[str, Any], timeout: float = 10.0
    ) -> IPCResponse:
        """
        Send command to update global parameters dynamically.
        """
        return self.send_command(
            command_type=CommandType.UPDATE_GLOBAL_PARAM, args=params, timeout=timeout
        )

    def check_env_alive(self) -> bool:
        """
        Check if the simulated environment is alive

        passed inspection env_status.json file to judge
        """
        status_file = os.path.join(self.simulation_dir, "env_status.json")
        if not os.path.exists(status_file):
            return False

        try:
            with open(status_file, "r", encoding="utf-8") as f:
                status = json.load(f)
            return status.get("status") == "alive"
        except (json.JSONDecodeError, OSError):
            return False


class SimulationIPCServer:
    """
    simulationIPCServer (used by simulation script side)

    Poll the command directory, execute the command and return the response
    """

    def __init__(self, simulation_dir: str):
        """
        initializationIPCserver

        Args:
            simulation_dir: Simulation data directory
        """
        self.simulation_dir = simulation_dir
        self.commands_dir = os.path.join(simulation_dir, "ipc_commands")
        self.responses_dir = os.path.join(simulation_dir, "ipc_responses")

        # Make sure the directory exists
        os.makedirs(self.commands_dir, exist_ok=True)
        os.makedirs(self.responses_dir, exist_ok=True)

        # environmental status
        self._running = False

    def start(self):
        """Mark server as running"""
        self._running = True
        self._update_env_status("alive")

    def stop(self):
        """Mark server as stopped"""
        self._running = False
        self._update_env_status("stopped")

    def _update_env_status(self, status: str):
        """Update environment state file"""
        status_file = os.path.join(self.simulation_dir, "env_status.json")
        with open(status_file, "w", encoding="utf-8") as f:
            json.dump(
                {"status": status, "timestamp": datetime.now().isoformat()},
                f,
                ensure_ascii=False,
                indent=2,
            )

    def poll_commands(self) -> Optional[IPCCommand]:
        """
        Poll the command directory and return the first pending command

        Returns:
            IPCCommand or None
        """
        if not os.path.exists(self.commands_dir):
            return None

        # Get command files sorted by time
        command_files = []
        for filename in os.listdir(self.commands_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(self.commands_dir, filename)
                command_files.append((filepath, os.path.getmtime(filepath)))

        command_files.sort(key=lambda x: x[1])

        for filepath, _ in command_files:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return IPCCommand.from_dict(data)
            except (json.JSONDecodeError, KeyError, OSError) as e:
                logger.warning(f"Failed to read command file: {filepath}, {e}")
                continue

        return None

    def send_response(self, response: IPCResponse):
        """
        Send response

        Args:
            response: IPCresponse
        """
        if not is_safe_id(response.command_id):
            logger.warning(f"Invalid command_id in response: {response.command_id}")
            return

        response_file = os.path.join(self.responses_dir, f"{response.command_id}.json")
        with open(response_file, "w", encoding="utf-8") as f:
            json.dump(response.to_dict(), f, ensure_ascii=False, indent=2)

        # Delete command file
        command_file = os.path.join(self.commands_dir, f"{response.command_id}.json")
        try:
            os.remove(command_file)
        except OSError:
            pass

    def send_success(self, command_id: str, result: Dict[str, Any]):
        """Send successful response"""
        self.send_response(
            IPCResponse(
                command_id=command_id, status=CommandStatus.COMPLETED, result=result
            )
        )

    def send_error(self, command_id: str, error: str):
        """Send error response"""
        self.send_response(
            IPCResponse(command_id=command_id, status=CommandStatus.FAILED, error=error)
        )
