# Clock Timer Health

A Python-based health timer that reminds you to stand up and take breaks at regular intervals. Designed to improve your health and productivity by encouraging movement throughout the day.

## Features

- ⏱️ **Customizable Intervals**: Set reminder intervals from 1 minute to 240 minutes (4 hours)
- 🔔 **Desktop Notifications**: Visual popups with sound alerts to grab your attention
- 🎨 **Color-Coded Breaks**:
  - Light blue for regular 2-minute stretch breaks
  - Light red for longer 10-minute movement breaks (every 4 notifications by default, customizable)
- ⏸️ **Pause/Resume**: Press `Ctrl+Shift+Z` to pause and resume the timer
- ⏭️ **Skip to Next Round**: Press `Ctrl+Shift+I` to jump immediately to the next reminder round
- 🖥️ **Cross-Platform**: Works on Windows, macOS, and Linux
- ⚡ **Lightweight**: Minimal dependencies, runs efficiently in the background

## Requirements

- Python 3.12 through 3.14
- The test suite passes locally on Python 3.14.11; Python 3.12 and 3.13 have not been validated in this change

- Windows, macOS, or Linux

## Installation

### Using PDM (Recommended)

```bash
# Clone the repository
git clone https://github.com/carlosdams/clock-timer-health.git
cd clock-timer-health

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

#Install PDM
python -m pip install pdm

# Install with PDM
pdm install

# Run the timer
pdm run python -m clock_timer.main
```

### Manual Installation

```bash
# Clone the repository
git clone https://github.com/carlosdams/clock-timer-health.git
cd clock-timer-health

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the timer
python -m clock_timer.main
```

## Building an Executable (Windows)

To create a standalone `.exe` file that doesn't require Python to be installed:

### Automatic Build (Easiest)

Simply double-click `build.bat` in the project root. The executable will be created in the `dist` folder.

### Manual Build

```bash
# Install PyInstaller
pdm add --dev pyinstaller

# Build the executable
pyinstaller clock_timer.spec
```

After building, you'll find `Clock-Timer-Health.exe` in the `dist/` folder. You can:
- Run it directly
- Create a shortcut on your desktop
- Share it with others (no Python installation required)

## Usage

### Basic Usage

Start the timer with the default 15-minute interval:

```bash
python -m clock_timer.main
```

### Custom Intervals

Specify a custom interval in minutes:

```bash
# 30-minute intervals
python -m clock_timer.main --interval 30

# 45-minute intervals
python -m clock_timer.main --interval 45

# 1-hour intervals
python -m clock_timer.main --interval 60
```

### Custom Rounds

Specify the number of notifications before a long break:

```bash
# Long break every 3 notifications
python -m clock_timer.main --rounds 3

# Long break every 6 notifications
python -m clock_timer.main --rounds 6
```

### Controls

- **Stop Timer**: Press `Ctrl+C`
- **Pause/Resume**: Press `Ctrl+Shift+Z`
- **Skip to Next Round**: Press `Ctrl+Shift+I`

### Output Example

```
🔔 health timer started! You'll be reminded every 15 minutes.
Press Ctrl+C to stop the timer.
Press Ctrl+Shift+Z to pause/resume the timer.
Press Ctrl+Shift+I to skip to the next round.
⏱️  Remaining: 15:00

🔔 TIME TO STAND UP! Take a break and stretch! (3 notifications before long break)
```

## Configuration

### Default Settings

- **Interval**: 15 minutes
- **Break Duration**: 2 minutes for regular breaks, 10 minutes for long breaks
- **Notification Frequency**: Every 15 minutes (customizable)
- **Long Break**: Triggers every 4 notifications (customizable with --rounds)

### Sound

The timer plays a 500 Hz beep for 1 second on Windows. On other platforms, it uses the system bell character.

## Development

### Running Tests

```bash
# Run all tests
pdm run pytest tests/

# Run tests with verbose output
pdm run pytest tests/ -v
```

### Project Structure

```
clock-timer-health/
├── clock_timer/
│   ├── __init__.py
│   └── main.py           # Main timer application
├── tests/
│   ├── __init__.py
│   └── test_main.py      # Unit tests
├── clock_timer.spec      # PyInstaller configuration
├── build.bat             # Build script for creating executable
├── pyproject.toml        # Project configuration
├── pdm.lock              # Dependency lock file
└── README.md             # This file
```

### Code Quality

The project uses:
- **Black** for code formatting
- **Ruff** for linting
- **MyPy** for type checking
- **Pytest** for unit testing

To run quality checks:

```bash
pdm run black clock_timer tests
pdm run ruff check clock_timer tests
pdm run mypy clock_timer
```

## How It Works

1. **Timer Loop**: Runs in a background thread to avoid blocking the main application
2. **Notifications**: Every interval, a desktop popup appears with a sound alert
3. **Break Tracking**: Keeps track of notifications to trigger longer breaks every 4 times
4. **Pause State**: Uses threading events to smoothly pause and resume without losing time

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Author

Carlos Dams - [GitHub](https://github.com/carlosdams)
