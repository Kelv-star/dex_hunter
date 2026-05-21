# Dex Hunter Bot - Development Setup

## Quick Start (PowerShell)

### First Time Setup
```powershell
..\activate.ps1
```

This will:
- Activate the virtual environment
- Show you the Python path and version
- Print available commands

### Run the Bot
```powershell
python run_bot.py
```

---

## Manual Setup (if needed)

### Create Virtual Environment
```powershell
python -m venv .venv
```

### Activate It
```powershell
& .\.venv\Scripts\Activate.ps1
```

If you get an execution policy error, run this first:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Install Dependencies
```powershell
pip install -r requirements.txt
```

---

## Verify Everything Works

```powershell
python --version
where python  # Should point to .\.venv\Scripts\python.exe
```

---

## Troubleshooting

### "Activate.ps1 is not recognized"
This means the venv was corrupted. Rebuild it:
```powershell
Remove-Item -Recurse -Force .venv
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### "Cannot be loaded because running scripts is disabled"
Run once:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:
```powershell
& .\.venv\Scripts\Activate.ps1
```

---

## Environment Requirements

- Python 3.10+ (tested with 3.14.5)
- Windows 10+
- PowerShell 5.0+
- All dependencies in `requirements.txt`

---

## What's in the Venv?

- `python-telegram-bot[job-queue]>=21.0` - Telegram bot framework
- `python-dotenv==1.0.1` - Environment variable management
- `httpx` - Async HTTP client
- `APScheduler` - Job scheduling

All automatically installed via `pip install -r requirements.txt`.
