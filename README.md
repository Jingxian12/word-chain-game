# Word Chain Game

## 1. Project Overview

An AI-powered word chain game featuring three difficulty levels, creativity-based scoring, cascade bonuses, persistent player statistics, and a Top 10 leaderboard.

## 2. Prerequisites

- Visual Studio Code (VS Code)
- Python 3.12.6
- Node.js v26.13.1
- npm 11.20.0
- Google Gemini API Key
- Internet connection

## 3. Backend Setup

1. Open the project folder in VS Code.
2. Open a new terminal by selecting **View > Terminal > New Terminal**.
3. Select **Command Prompt (CMD)** as the terminal profile.
4. Navigate to the backend directory:

```cmd
cd backend
```

5. Create and activate a virtual environment:

```cmd
python -m venv env
env\Scripts\activate
```

6. Install the required dependencies:

```cmd
pip install -r requirements.txt
```

## 4. Environment Variables

Create a `.env` file inside the `backend/` directory and add:

```env
GOOGLE_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with a valid Gemini API key obtained from [Google AI Studio](https://aistudio.google.com/apikey).

## 5. Frontend Setup

Open a second terminal in VS Code from the project root directory.

Navigate to the frontend directory and install the required dependencies:

```cmd
cd frontend
npm install
```

## 6. Running the Application Locally

### Terminal 1 — Backend

Ensure the virtual environment is activated and run the following command inside the `backend/` directory:

```cmd
uvicorn main:app --reload
```

- Backend API: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs

The SQLite database is initialized automatically when the backend starts.

### Terminal 2 — Frontend

Run the following command inside the `frontend/` directory:

```cmd
npm run dev
```

Open http://localhost:5173 in a web browser to start the game.

Keep both terminals running while using the application.