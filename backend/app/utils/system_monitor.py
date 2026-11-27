# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

import threading
import time
from typing import Dict, Any
from app.utils.socket_events import socketio

try:
    import psutil
except ImportError:
    psutil = None


def get_system_stats() -> Dict[str, Any]:
    """
    Get current system resource usage
    """
    if psutil is None:
        return {
            "cpu_percent": 0.0,
            "memory_percent": 0.0,
            "memory_used_mb": 0.0,
            "memory_total_mb": 0.0,
        }
    cpu_percent = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory()
    return {
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent,
        "memory_used_mb": memory.used / (1024 * 1024),
        "memory_total_mb": memory.total / (1024 * 1024),
    }


class SystemMonitor:
    def __init__(self, interval=2.0):
        self.interval = interval
        self._running = False
        self._thread = None

        # Keep track of old network IO to calculate current usage (speed)
        if psutil is not None:
            self._last_net_io = psutil.net_io_counters()
        else:
            self._last_net_io = None
        self._last_time = time.time()

    def start(self):
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join()

    def _monitor_loop(self):
        while self._running:
            try:
                # Basic CPU and Memory usage
                stats = get_system_stats()

                # Network usage
                if psutil is not None and self._last_net_io is not None:
                    current_net_io = psutil.net_io_counters()
                    current_time = time.time()
                    time_diff = current_time - self._last_time

                    if time_diff > 0:
                        bytes_sent_per_sec = (
                            current_net_io.bytes_sent - self._last_net_io.bytes_sent
                        ) / time_diff
                        bytes_recv_per_sec = (
                            current_net_io.bytes_recv - self._last_net_io.bytes_recv
                        ) / time_diff
                    else:
                        bytes_sent_per_sec = 0
                        bytes_recv_per_sec = 0

                    self._last_net_io = current_net_io
                    self._last_time = current_time

                    # Add network metrics to stats
                    stats.update(
                        {
                            "network_sent_kbps": bytes_sent_per_sec / 1024,
                            "network_recv_kbps": bytes_recv_per_sec / 1024,
                        }
                    )
                else:
                    stats.update(
                        {
                            "network_sent_kbps": 0.0,
                            "network_recv_kbps": 0.0,
                        }
                    )

                # Emit system resource metrics via WebSocket
                socketio.emit("system_metrics", stats)
            except Exception as e:
                print(f"Error in system monitor: {e}")

            time.sleep(self.interval)


# Singleton instance
system_monitor = SystemMonitor()
