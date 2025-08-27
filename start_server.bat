@echo off
echo Starting Organoid Analysis Server...
echo.

REM Check if virtual environment exists
if not exist "organoid_app" (
    echo Creating virtual environment...
    python -m venv organoid_app
    if errorlevel 1 (
        echo Virtual environment creation failed
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call organoid_app\Scripts\activate.bat
if errorlevel 1 (
    echo Virtual environment activation failed
    pause
    exit /b 1
)

REM Check if in virtual environment
python -c "import sys; print('Virtual environment activated' if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix) else 'Virtual environment NOT activated')"

REM Check Flask installation
echo.
echo Checking dependencies...
python -c "import flask; print('Flask version:', flask.__version__)" 2>nul
if errorlevel 1 (
    echo Flask not installed, installing dependencies...
    pip install flask==2.0.3 flask-cors==3.0.10 numpy==1.19.5
    if errorlevel 1 (
        echo Dependency installation failed
        pause
        exit /b 1
    )
) else (
    echo Flask is installed
)

REM Start server
echo.
echo Starting backend server...
echo Server URL: http://localhost:5000
echo Press Ctrl+C to stop server
echo.

REM Ensure backend directory exists
if not exist "backend" (
    echo Backend directory not found
    pause
    exit /b 1
)

cd backend
echo Current directory: %CD%
echo Starting Flask application...

python app.py
if errorlevel 1 (
    echo Server startup failed
    pause
    exit /b 1
)

pause
