from unittest.mock import patch


class MockVirtualMemory:
    def __init__(self, percent, used, total):
        self.percent = percent
        self.used = used
        self.total = total


class MockNetIO:
    def __init__(self, bytes_sent, bytes_recv):
        self.bytes_sent = bytes_sent
        self.bytes_recv = bytes_recv


def test_get_system_stats():
    with patch("app.utils.system_monitor.psutil") as mock_psutil_local:
        mock_psutil_local.cpu_percent.return_value = 25.5
        mock_psutil_local.virtual_memory.return_value = MockVirtualMemory(
            percent=60.0, used=6000 * 1024 * 1024, total=10000 * 1024 * 1024
        )

        import app.utils.system_monitor as system_monitor_module

        # Call function
        stats = system_monitor_module.get_system_stats()

        # Assertions
        assert stats["cpu_percent"] == 25.5
        assert stats["memory_percent"] == 60.0
        assert stats["memory_used_mb"] == 6000.0
        assert stats["memory_total_mb"] == 10000.0


@patch("app.utils.system_monitor.socketio")
@patch("time.time")
@patch("time.sleep")
def test_system_monitor_loop(mock_sleep, mock_time, mock_socketio_in_module):
    with patch("app.utils.system_monitor.psutil") as mock_psutil_local:
        import app.utils.system_monitor as system_monitor_module

        # Setup mocks
        mock_time.side_effect = [100.0, 102.0]  # Initial time and first loop time

        # We need 2 calls for net_io_counters: one in __init__ and one in the loop
        mock_psutil_local.net_io_counters.side_effect = [
            MockNetIO(bytes_sent=1000, bytes_recv=2000),  # Initial in __init__
            MockNetIO(bytes_sent=2024, bytes_recv=4048),  # First loop
        ]
        mock_psutil_local.cpu_percent.return_value = 10.0
        mock_psutil_local.virtual_memory.return_value = MockVirtualMemory(
            percent=50.0, used=512 * 1024 * 1024, total=1024 * 1024 * 1024
        )

        # Mock sleep to raise an exception to break the loop after one iteration
        mock_sleep.side_effect = InterruptedError("Break loop")

        monitor = system_monitor_module.SystemMonitor(interval=2.0)
        monitor._running = True

        try:
            monitor._monitor_loop()
        except InterruptedError:
            pass

        mock_socketio_in_module.emit.assert_called_once()
        args, kwargs = mock_socketio_in_module.emit.call_args
        assert args[0] == "system_metrics"
        stats = args[1]
        assert stats["cpu_percent"] == 10.0
        assert stats["memory_percent"] == 50.0
        assert stats["network_sent_kbps"] == 0.5
        assert stats["network_recv_kbps"] == 1.0


def test_system_monitor_start_stop():
    with (
        patch("threading.Thread") as mock_thread,
        patch("app.utils.system_monitor.psutil") as mock_psutil_local,
    ):
        import app.utils.system_monitor as system_monitor_module

        # Reset side_effect from previous test
        mock_psutil_local.net_io_counters.side_effect = None
        mock_psutil_local.net_io_counters.return_value = MockNetIO(
            bytes_sent=1000, bytes_recv=2000
        )

        monitor = system_monitor_module.SystemMonitor()
        monitor.start()
        assert monitor._running is True
        mock_thread.assert_called_once()

        # Mock the thread object to test stop()
        mock_thread_instance = mock_thread.return_value
        monitor._thread = mock_thread_instance

        monitor.stop()
        assert monitor._running is False
        mock_thread_instance.join.assert_called_once()
