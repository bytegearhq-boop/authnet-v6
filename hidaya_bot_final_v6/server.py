"""
Inferno Bot - Hidaya Gateway API Server
FastAPI server for hosting the gateway as a REST API
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict
import uvicorn
import sqlite3
import json
from datetime import datetime
from contextlib import asynccontextmanager
from hidaya_fast_module import process_hidaya_fast as process_hidaya_card
from utils import CardValidator, ResponseParser, Logger, DatabaseHelper
from config import API_HOST, API_PORT, DB_PATH

# ==========================================
# Lifespan Management (Modern FastAPI)
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    print("Starting Inferno Bot - Hidaya Gateway API Server...")
    print(f"API Documentation: http://{API_HOST}:{API_PORT}/docs")
    print("Initializing database...")
    init_database()
    print("Database initialized successfully")
    yield
    # Shutdown logic
    print("Shutting down API server...")

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="Inferno Bot - Hidaya Gateway API",
    description="REST API for checking credit cards via Hidaya Foundation gateway",
    version="1.1.0",
    lifespan=lifespan
)

# ==========================================
# Request/Response Models
# ==========================================

class CardCheckRequest(BaseModel):
    """Request model for card check"""
    card_data: str  # Format: cc|mm|yy|cvv
    user_id: Optional[int] = None
    username: Optional[str] = None


class CardCheckResponse(BaseModel):
    """Response model for card check"""
    success: bool
    cc: str
    status: str
    response: str
    bin: Dict
    timestamp: str
    message: Optional[str] = None


class UserRegisterRequest(BaseModel):
    """Request model for user registration"""
    user_id: int
    username: str


# ==========================================
# Database Functions
# ==========================================

def init_database():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            plan TEXT DEFAULT 'basic',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Command logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            command TEXT,
            card_bin TEXT,
            status TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()


def log_command(user_id: int, command: str, card_bin: str, status: str):
    """Log command usage to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO command_logs (user_id, command, card_bin, status) VALUES (?, ?, ?, ?)",
            (user_id, command, card_bin, status)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Logging error: {e}")


# ==========================================
# API Endpoints
# ==========================================

@app.get("/")
async def root():
    """Root endpoint showing API status"""
    return {
        "status": "online",
        "service": "Inferno Bot Hidaya Gateway API",
        "version": "1.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/api/check", response_model=CardCheckResponse)
async def check_card(request: CardCheckRequest, background_tasks: BackgroundTasks):
    """
    Check a credit card through the Hidaya gateway
    """
    try:
        # Process the card
        result = process_hidaya_card(request.card_data)
        
        # Log the command in background
        if request.user_id:
            background_tasks.add_task(
                log_command, 
                request.user_id, 
                "api_check", 
                request.card_data[:6], 
                result["status"]
            )
        
        return CardCheckResponse(
            success=True,
            cc=result["cc"],
            status=result["status"],
            response=result["response"],
            bin=result["bin"],
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": f"Error processing card: {str(e)}", "timestamp": datetime.now().isoformat()}
        )


@app.post("/api/users/register")
async def register_user(request: UserRegisterRequest):
    """Register a new user in the database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (request.user_id, request.username)
        )
        conn.commit()
        conn.close()
        return {"success": True, "message": f"User {request.user_id} registered"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """Get API usage statistics"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM command_logs")
        total_checks = cursor.fetchone()[0]
        
        cursor.execute("SELECT status, COUNT(*) FROM command_logs GROUP BY status")
        status_counts = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            "total_users": total_users,
            "total_checks": total_checks,
            "status_breakdown": status_counts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==========================================
# Main Execution
# ==========================================

if __name__ == "__main__":
    # Run the server
    # host="0.0.0.0" allows access from outside the VPS
    uvicorn.run(app, host=API_HOST, port=API_PORT)
