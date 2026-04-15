# Local Setup Guide - Social Media Monitoring (SMM) Tool

Follow these steps to set up and run the SMM Tool on your local machine.

## Prerequisites

- **Python 3.8+**
- **Node.js 16+** and **npm**
- **Redis** (optional, for background tasks)
- **PostgreSQL** (optional, defaults to SQLite if not provided)

## 1. Backend Setup

1. **Navigate to the root directory.**
2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```
4. **Configure environment variables:**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and provide your API keys (Twitter, Facebook, etc.).
   - If you don't have PostgreSQL running, the app will automatically use **SQLite** (`smm_data.db`).
5. **Initialize the database:**
   - (Optional) If you want to create tables manually, you can run a script or let SQLAlchemy handle it on startup.
6. **Run the Backend API:**
   ```bash
   python -m backend.main
   ```
   The API will be available at `http://localhost:8000`.

## 2. Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```
2. **Install dependencies:**
   ```bash
   npm install
   ```
3. **Run the Frontend application:**
   ```bash
   npm start
   ```
   The application will be available at `http://localhost:3000`.

## 3. Running with Docker (Alternative)

If you have Docker and Docker Compose installed:

1. **Run all services:**
   ```bash
   docker-compose up --build
   ```
   This will start the PostgreSQL database, Redis, and the Backend API.

## 4. Troubleshooting

- **Import Errors:** Ensure you are running the backend from the root directory using `python -m backend.main`.
- **Database Connection:** If using PostgreSQL, ensure the `DATABASE_URL` in `.env` is correct and the database is reachable.
- **Redis/Celery:** If Redis is not running, background fetching tasks might fail, but the main API will still work with a warning.
