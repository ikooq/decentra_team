@echo off
echo Starting Decentrathon 4.0 Development Server...
echo.

cd backend

REM Check if .env exists
if not exist .env (
    echo Creating .env file from template...
    copy env.example .env
    echo .env file created!
)

REM Install dependencies
echo Installing dependencies...
python -m pip install -r requirements.txt

REM Start the server
echo.
echo Starting server...
echo Backend API: http://127.0.0.1:8000
echo API Docs: http://127.0.0.1:8000/docs
echo Frontend: Open frontend/index.html in your browser
echo Press Ctrl+C to stop
echo.

python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000

pause

