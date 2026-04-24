"""Tests for main module."""

import sys
import time
import threading
from unittest.mock import ANY, MagicMock, patch

from clock_timer.main import HealthTimer


def test_timer_initialization():
    """Test timer initializes with correct interval."""
    timer = HealthTimer(interval_minutes=15)
    assert timer.interval_seconds == 15 * 60
    assert not timer.is_running
    assert timer.rounds_before_long_break == 4  # default value


def test_timer_start_stop():
    """Test timer can start and stop."""
    timer = HealthTimer(interval_minutes=1)  # Short interval for testing

    # Start timer
    timer.start()
    assert timer.is_running
    assert timer.timer_thread is not None
    assert timer.timer_thread.is_alive()

    # Stop timer
    timer.stop()
    assert not timer.is_running

    # Wait a bit for thread to finish
    if timer.timer_thread:
        timer.timer_thread.join(timeout=1)


def test_notification_with_mocks():
    """Test notification methods are called."""
    timer = HealthTimer(interval_minutes=1)

    with patch('clock_timer.main.HAS_TKINTER', True), \
         patch('clock_timer.main.HAS_WINSOUND', True), \
         patch('clock_timer.main.winsound.Beep') as mock_beep, \
         patch.object(timer, '_show_popup'):

        timer._show_notification()

        # Check that sound and popup were attempted
        mock_beep.assert_called_once_with(500, 1000)
        timer._show_popup.assert_called_once()


def test_notification_counter_every_fourth():
    """Test every 4th notification has the longer-break message and counter cycles."""
    timer = HealthTimer(interval_minutes=1)

    with patch('clock_timer.main.HAS_TKINTER', True), \
         patch('clock_timer.main.HAS_WINSOUND', True), \
         patch('clock_timer.main.winsound.Beep'), \
         patch.object(timer, '_show_popup') as mock_popup, \
         patch('clock_timer.main.print') as mock_print:

        for _ in range(4):
            timer._show_notification()

        assert timer.notification_count == 0
        # Verify the 4th notification (long break) was called with LONG BREAK title
        assert mock_popup.call_args_list[-1][0][0] == "LONG BREAK"
        assert any('longer break' in str(call.args[0]) for call in mock_print.call_args_list)


def test_custom_rounds():
    """Test timer with custom rounds before long break."""
    timer = HealthTimer(interval_minutes=1, rounds_before_long_break=3)

    with patch('clock_timer.main.HAS_TKINTER', True), \
         patch('clock_timer.main.HAS_WINSOUND', True), \
         patch('clock_timer.main.winsound.Beep'), \
         patch.object(timer, '_show_popup') as mock_popup:

        # First two notifications should be regular
        timer._show_notification()
        assert timer.notification_count == 1

        timer._show_notification()
        assert timer.notification_count == 2

        # Third should be long break and reset counter
        timer._show_notification()
        assert timer.notification_count == 0
        assert mock_popup.call_args_list[-1][0][0] == "LONG BREAK"


def test_timer_validation():
    """Test timer interval validation."""
    # Valid intervals should work
    timer = HealthTimer(interval_minutes=30)
    assert timer.interval_seconds == 1800

    # Very short interval
    timer_short = HealthTimer(interval_minutes=1)
    assert timer_short.interval_seconds == 60


def test_skip_round_triggers_notification():
    """Test that skip_round triggers the timer notification immediately."""
    timer = HealthTimer(interval_minutes=1)
    notification_fired = threading.Event()

    def fake_notification():
        notification_fired.set()

    with patch.object(timer, '_show_notification', side_effect=fake_notification):
        timer.start()
        timer.skip_round()
        assert notification_fired.wait(timeout=1)
        timer.stop()


def test_setup_keyboard_listener_registers_hotkeys():
    """Test that keyboard hotkeys are registered when keyboard module is available."""
    timer = HealthTimer(interval_minutes=1)
    fake_keyboard = MagicMock()
    fake_keyboard.add_hotkey = MagicMock()

    with patch.dict(sys.modules, {'keyboard': fake_keyboard}):
        from clock_timer.main import setup_keyboard_listener

        setup_keyboard_listener(timer)

    assert fake_keyboard.add_hotkey.call_count == 2
    fake_keyboard.add_hotkey.assert_any_call('ctrl+shift+z', ANY)
    fake_keyboard.add_hotkey.assert_any_call('ctrl+shift+i', ANY)
