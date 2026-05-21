# Dex Hunter Bot - PowerShell Environment Setup
# Run this script to activate the virtual environment

# Set execution policy for this process
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

# Activate virtual environment
& .\.venv\Scripts\Activate.ps1

# Verify activation
Write-Host "`n✓ Virtual environment activated" -ForegroundColor Green
Write-Host "Python: $(python --version)" -ForegroundColor Cyan
Write-Host "Location: $env:VIRTUAL_ENV" -ForegroundColor Cyan
Write-Host "`nYou can now run:" -ForegroundColor Yellow
Write-Host "  python run_bot.py     # Start the bot" -ForegroundColor White
Write-Host "  pip install -r requirements.txt  # Install/update dependencies" -ForegroundColor White
