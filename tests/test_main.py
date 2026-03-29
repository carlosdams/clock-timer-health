"""Tests for main module."""

import time
import threading
from unittest.mock import patch, MagicMock

from clock_timer.main import ProductivityTimer


def test_timer_initialization():
    """Test timer initializes with correct interval."""
    timer = ProductivityTimer(interval_minutes=15)
    assert timer.interval_seconds == 15 * 60
    assert not timer.is_running


def test_timer_start_stop():
    """Test timer can start and stop."""
    timer = ProductivityTimer(interval_minutes=1)  # Short interval for testing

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


@patch('clock_timer.main.HAS_TKINTER', True)
@patch('clock_timer.main.HAS_WINSOUND', True)
def test_notification_with_mocks(mock_winsound, mock_tkinter):
    """Test notification methods are called."""
    timer = ProductivityTimer(interval_minutes=1)

    with patch('clock_timer.main.winsound.Beep') as mock_beep, \
         patch('clock_timer.main.messagebox.showinfo') as mock_showinfo:

        timer._show_notification()

        # Check that sound and popup were attempted
        mock_beep.assert_called_once_with(800, 1000)
        mock_showinfo.assert_called_once()


def test_timer_validation():
    """Test timer interval validation."""
    # Valid intervals should work
    timer = ProductivityTimer(interval_minutes=30)
    assert timer.interval_seconds == 1800

    # Very short interval
    timer_short = ProductivityTimer(interval_minutes=1)
    assert timer_short.interval_seconds == 60
