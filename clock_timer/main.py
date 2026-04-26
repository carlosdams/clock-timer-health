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


class HealthTimer:
    """A timer that reminds users to stand up at regular intervals."""

    def __init__(self, interval_minutes: int = 15, rounds_before_long_break: int = 4):
        self.interval_seconds = interval_minutes * 60
        self.is_running = False
        self.is_paused = False
        self.notification_count = 0
        self.rounds_before_long_break = rounds_before_long_break
        self.timer_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.skip_event = threading.Event()

    def start(self):
        """Start the health timer."""
        if self.is_running:
            print("Timer is already running!")
            return

        self.is_running = True
        self.stop_event.clear()
        self.pause_event.clear()
        self.skip_event.clear()
        self.remaining_seconds = self.interval_seconds
        self.timer_thread = threading.Thread(target=self._timer_loop, daemon=True)
        self.timer_thread.start()

        print(f"🔔 health timer started! You'll be reminded every {self.interval_seconds // 60} minutes.")
        print("Press Ctrl+C to stop the timer.")
        print("Press Ctrl+Shift+Z to pause/resume the timer.")
        print("Press Ctrl+Shift+I to skip to the next round.")
        self._print_remaining()

    def stop(self):
        """Stop the health timer."""
        if not self.is_running:
            print("Timer is not running.")
            return

        self.is_running = False
        self.stop_event.set()

        if self.timer_thread and self.timer_thread.is_alive():
            self.timer_thread.join(timeout=1)

        print("⏹️  health timer stopped.")

    def pause(self):
        """Pause the health timer."""
        if self.is_paused:
            self.is_paused = False
            self.pause_event.clear()
            print("▶️  Timer resumed.")
            self._print_remaining()
        else:
            self.is_paused = True
            self.pause_event.set()
            self._print_remaining()
            print("⏸️  Timer paused. Press Ctrl+Shift+Z again to resume.")

    def skip_round(self):
        """Skip to the next round immediately."""
        if not self.is_running:
            print("Timer is not running.")
            return

        self.skip_event.set()
        if self.is_paused:
            self.is_paused = False
            self.pause_event.clear()
        print("⏭️  Skipping to next round...")

    def _format_time(self, seconds: float) -> str:
        minutes, secs = divmod(int(round(seconds)), 60)
        return f"{minutes:02d}:{secs:02d}"

    def _print_remaining(self):
        print(f"⏱️  Remaining: {self._format_time(self.remaining_seconds)}")

    def _timer_loop(self):
        """Main timer loop that runs in a separate thread."""
        while not self.stop_event.is_set():
            interval_end = time.monotonic() + self.remaining_seconds

            while not self.stop_event.is_set() and not self.is_paused and not self.skip_event.is_set():
                now = time.monotonic()
                if now >= interval_end:
                    break

                self.remaining_seconds = max(0.0, interval_end - now)
                time.sleep(min(0.2, interval_end - now))

            if self.stop_event.is_set():
                break

            if self.skip_event.is_set():
                self.skip_event.clear()
            elif self.is_paused:
                self.remaining_seconds = max(0.0, interval_end - time.monotonic())
                while self.is_paused and not self.stop_event.is_set() and not self.skip_event.is_set():
                    time.sleep(0.1)

                if self.skip_event.is_set():
                    self.skip_event.clear()
                if self.is_paused:
                    continue
                continue

            # interval reached or requested skip
            self.remaining_seconds = 0
            self._show_notification()

            # reset for next round
            self.remaining_seconds = self.interval_seconds

    def _show_notification(self):
        """Show notification with sound and pop-up message."""
        self.notification_count += 1
        is_long_break = self.notification_count == self.rounds_before_long_break

        if is_long_break:
            console_message = "🔔 TIME TO STAND UP! Take a longer break"
            popup_title = "LONG BREAK"
            popup_text = (
                "Stand up and take a longer break!\n\n"
                "Walk and move for 10 minutes."
            )
        else:
            remaining = self.rounds_before_long_break - self.notification_count
            console_message = (
                f"🔔 TIME TO STAND UP! Take a break and stretch! "
                f"({remaining} notifications before long break)"
            )
            popup_title = "Time to Stand Up!"
            popup_text = (
                "Stand up and stretch!\n"
                "Take a 2-minute break to improve your health.\n\n"
                f"{remaining} notifications before the next long break"
            )

        self._play_sound()
        bg_color = '#FFB6C1' if is_long_break else '#ADD8E6'
        self._show_popup(popup_title, popup_text, bg_color=bg_color)
        print(console_message)

        if is_long_break:
            self.notification_count = 0

    def _show_popup(self, title: str, text: str, bg_color: str = '#f0f0f0'):
        """Show a custom pop-up notification message with customizable background color."""
        try:
            if HAS_TKINTER:
                # Create a hidden root window
                root = tk.Tk()
                root.withdraw()  # Hide the main window

                # Create custom dialog
                dialog = tk.Toplevel(root)
                dialog.title(title)
                dialog.geometry("360x180")  # Set size
                dialog.attributes('-topmost', True)  # Bring to front
                dialog.resizable(False, False)  # Prevent resizing

                # Configure background color
                dialog.configure(bg=bg_color)

                # Create label for message
                message_label = tk.Label(
                    dialog,
                    text=text,
                    bg=bg_color,  # Match dialog background
                    fg='#000000',  # Black text
                    font=('Roboto', 12),
                    wraplength=350,
                    justify='left'
                )
                message_label.pack(pady=20, padx=20)

                # Create OK button
                ok_button = tk.Button(
                    dialog,
                    text="OK",
                    command=dialog.destroy,
                    bg="#84C686",  # Green background
                    fg='white',    # White text
                    font=('Roboto', 10, 'bold'),
                    width=10
                )
                ok_button.pack(pady=(0, 20))

                # Center the dialog on screen
                dialog.update_idletasks()
                x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
                y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
                dialog.geometry(f"+{x}+{y}")

                # Make it modal (blocks until closed)
                dialog.grab_set()
                dialog.focus_set()
                dialog.wait_window()

                root.destroy()
            else:
                # Fallback: print to console
                print(f"🔔 POPUP: {text}")
        except Exception as e:
            print(f"Could not show popup: {e}")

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

def setup_keyboard_listener(timer):

    """Set up keyboard listener for Ctrl+Shift+Z and Ctrl+Shift+I on Windows."""
    try:
        import keyboard

        def on_hotkey_pause():
            timer.pause()

        def on_hotkey_skip():
            timer.skip_round()

        # Register Ctrl+Shift+Z hotkey for pause/resume
        keyboard.add_hotkey('ctrl+shift+z', on_hotkey_pause)
        # Register Ctrl+Shift+I hotkey for skip round
        keyboard.add_hotkey('ctrl+shift+i', on_hotkey_skip)
        print("✓ Keyboard listener activated for Ctrl+Shift+Z (pause/resume) and Ctrl+Shift+I (skip round)")
    except ImportError:
        print("⚠️  'keyboard' library not found. Install with: pip install keyboard")
        print("   Ctrl+Shift+Z pause/resume and Ctrl+Shift+I skip functionality will not be available.")
    except Exception as e:
        print(f"⚠️  Could not set up keyboard listener: {e}")


def main():
    """Run the clock timer application."""
    parser = argparse.ArgumentParser(
        description="Clock Timer Health - Remind yourself to stand up regularly",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m clock_timer.main              # Start with default 15-minute intervals
  python -m clock_timer.main --interval 45  # Start with 45-minute intervals
  python -m clock_timer.main --interval 60  # Start with 1-hour intervals
        """
    )

    parser.add_argument(
        '--interval',
        type=int,
        default=15,
        help='Timer interval in minutes (default: 15)'
    )

    parser.add_argument(
        '--rounds',
        type=int,
        default=4,
        help='Number of notification rounds before a long break (default: 4)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Clock Timer Health 0.1.0'
    )

    args = parser.parse_args()

    # Validate interval
    if args.interval < 1:
        print("❌ Error: Interval must be at least 1 minute.")
        sys.exit(1)

    if args.interval > 240:  # 4 hours
        print(f"⚠️  Warning: Very long interval ({args.interval} minutes). Consider shorter intervals for better health benefits.")

    # Validate rounds
    if args.rounds < 1:
        print("❌ Error: Rounds must be at least 1.")
        sys.exit(1)

    # Create and start timer
    timer = HealthTimer(args.interval, rounds_before_long_break=args.rounds)

    # Set up keyboard listener for Ctrl+Shift+Z (Windows-specific)
    setup_keyboard_listener(timer)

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
