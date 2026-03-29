"""Main entry point for the clock timer application."""

import argparse
import threading
import time
import sys
from typing import Optional

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

try:
    import tkinter as tk
    from tkinter import messagebox
    HAS_TKINTER = True
except ImportError:
    HAS_TKINTER = False


class ProductivityTimer:
    """A timer that reminds users to stand up at regular intervals."""

    def __init__(self, interval_minutes: int = 30):
        self.interval_seconds = interval_minutes * 60
        self.is_running = False
        self.timer_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()

    def start(self):
        """Start the productivity timer."""
        if self.is_running:
            print("Timer is already running!")
            return

        self.is_running = True
        self.stop_event.clear()
        self.timer_thread = threading.Thread(target=self._timer_loop, daemon=True)
        self.timer_thread.start()

        print(f"🔔 Productivity timer started! You'll be reminded every {self.interval_seconds // 60} minutes.")
        print("Press Ctrl+C to stop the timer.")

    def stop(self):
        """Stop the productivity timer."""
        if not self.is_running:
            print("Timer is not running.")
            return

        self.is_running = False
        self.stop_event.set()

        if self.timer_thread and self.timer_thread.is_alive():
            self.timer_thread.join(timeout=1)

        print("⏹️  Productivity timer stopped.")

    def _timer_loop(self):
        """Main timer loop that runs in a separate thread."""
        while not self.stop_event.is_set():
            # Wait for the interval
            if self.stop_event.wait(self.interval_seconds):
                break  # Stop event was set

            # Time to alert!
            self._show_notification()

    def _show_notification(self):
        """Show notification with sound and pop-up message."""
        # Play sound alert
        self._play_sound()

        # Show pop-up notification
        self._show_popup()

        print("🔔 TIME TO STAND UP! Take a break and stretch!")

    def _play_sound(self):
        """Play a sound alert."""
        try:
            if HAS_WINSOUND:
                # Use Windows system beep
                winsound.Beep(500, 1000)  # 500 Hz for 1 second
            else:
                # Fallback: print beep character (may not work on all terminals)
                print('\a', end='', flush=True)
        except Exception as e:
            print(f"Could not play sound: {e}")

    def _show_popup(self):
        """Show a pop-up notification message."""
        try:
            if HAS_TKINTER:
                # Create a hidden root window
                root = tk.Tk()
                root.withdraw()  # Hide the main window
                root.attributes('-topmost', True)  # Bring to front

                # Show message box
                messagebox.showinfo(
                    "Time to Stand Up!",
                    "It's time to stand up and stretch!\n\nTake a 2-minute break to improve your health and productivity."
                )

                root.destroy()
            else:
                # Fallback: print to console
                print("🔔 POPUP: Time to stand up and stretch!")
        except Exception as e:
            print(f"Could not show popup: {e}")


def main():
    """Run the clock timer application."""
    parser = argparse.ArgumentParser(
        description="Clock Timer Productivity - Remind yourself to stand up regularly",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m clock_timer.main              # Start with default 30-minute intervals
  python -m clock_timer.main --interval 45  # Start with 45-minute intervals
  python -m clock_timer.main --interval 60  # Start with 1-hour intervals
        """
    )

    parser.add_argument(
        '--interval',
        type=int,
        default=30,
        help='Timer interval in minutes (default: 30)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Clock Timer Productivity 0.1.0'
    )

    args = parser.parse_args()

    # Validate interval
    if args.interval < 1:
        print("❌ Error: Interval must be at least 1 minute.")
        sys.exit(1)

    if args.interval > 480:  # 8 hours
        print("⚠️  Warning: Very long interval ({args.interval} minutes). Consider shorter intervals for better health benefits.")

    # Create and start timer
    timer = ProductivityTimer(args.interval)

    try:
        timer.start()

        # Keep the main thread alive
        while timer.is_running:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n⏹️  Stopping timer...")
        timer.stop()
    except Exception as e:
        print(f"❌ Error: {e}")
        timer.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
