""" Application: PPPPdev    (P4)
    File: app/main.py  
    
    This is the main entry point for the P4 FastAPI application.
    It sets up the application, including the database connection,
    CORS middleware, and API routes.
    The Database used is PostgreSQL, accessed asynchronously via SQLAlchemy 2.
    The application uses an async lifespan context manager to handle startup 
    and shutdown events, such as creating database tables and disposing of 
    the connection pool.  
    The API includes a health check endpoint and routes for managing users.

    Developer: Rudy J. (rudy2058@gmail.com)

    Develoment mode: 1 for now.
    
    - Data Base connections using  SQLAlchemy : Debug in process 
  - 0: No DB, testing and development mode
  - 1: SQLite database  
  - 2: PostgreSQL (server must be running and ready)

    Requiments: PostgreSQL must be running for full production mode. 
        The application uses asynchronous database connections via SQLAlchemy 2, FastAPI

      To run the app. first time, follow these steps:
      1. Use the venv to run 
      2. Start PostgreSQL and create a user: ppp_user 
      3. DB init in process - need first time init logic
      4. Check if a virtual environment is active, if not, create one and activate it by:
            - On Windows: `python -m venv venv` and `venv\Scripts\activate`
            - On macOS/Linux: `python3 -m venv venv` and `source venv/bin/activate`

       
    To run or restart the app, follow these steps:

      1. Run the app in this folder: 
      : `uvicorn app.main:app --reload`
      2. Access API docs at http://localhost:8000/docs  
      
    """



from contextlib import asynccontextmanager
from datetime import datetime
import select
import sys
import threading
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.core.config import settings
from app.db.database import engine, Base
from app.routers import users

# Splash screen or banner for the application
SPLASH_SCREEN = "Public Policy and Personality Profile tool"

# Track startup time for house keeping - use fixed-point time format to keep it simple
startup_time = None

# 0: No DB, testing and development mode; 1: SQLite; 2: PostgreSQL
DB_INIT = 0
DB_ROUTER_ENABLED = DB_INIT != 0

# Debug and Dev command loop for testing and development purposes
command_loop_stop = threading.Event()


def command_loop(stop_event: threading.Event) -> None:
    print("*** Command loop started. Type a command and press Enter. ***")
    while not stop_event.is_set():
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"\r{timestamp} - Enter command: ", end="", flush=True)
        ready, _, _ = select.select([sys.stdin], [], [], 1.0)
        if ready:
            line = sys.stdin.readline()
            if not line:
                break
            command = line.strip()
            if command.lower() == "exit":
                print("\n*** Exit command received. Stopping command loop. ***")
                stop_event.set()
                break
                            
            print(f"\nYou entered: {command} - doing nothing ")
    print("\n*** Command loop stopped. ***")

# Here is where the action starts. 
# The FastAPI app is created, CORS middleware is added, and the lifespan
# context manager is defined to handle startup and shutdown events. 
# The command loop runs in a separate thread for development purposes,
#  allowing the developer to enter commands while the app is running.

@asynccontextmanager
async def lifespan(app: FastAPI):
    global startup_time
    startup_time = time.perf_counter() # use fixed-point time format to keep it simple
    print(f"*** App startup at {startup_time:.2f}") # debug
    
    if DB_INIT:
        # Startup — create tables (use Alembic in production)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    else:
        print("*** DB initialization skipped because DB_INIT=0 ***")

    command_thread = threading.Thread(target=command_loop, args=(command_loop_stop,), daemon=True)
    command_thread.start()

    yield

    # normal shutdown processes
    
    command_loop_stop.set()
    command_thread.join(timeout=1.0)

    if DB_INIT:
        # Shutdown — dispose connection pool
        await engine.dispose()
    print("*** Server Exited ***")
    

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="PostgreSQL CRUD API — Users  |  Python 3 + FastAPI + SQLAlchemy 2",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# adding a middleware to set a cookie named "connected_token" 
# with a timestamp value for each HTTP request.
# Why use a middleware for a cookie? Is there a direct way? TBD for now.
@app.middleware("http")
async def connected_cookie_middleware(request: Request, call_next):
    response = await call_next(request)
    token = f"connected:{datetime.timestamp(datetime.now( ))}"
    response.set_cookie(
        key="connected_token",
        value=token,
        httponly=False,
        samesite="lax",
        max_age=120,
    )
    return response

if DB_ROUTER_ENABLED:
    app.include_router(users.router, prefix="/api/v1")
else:
    print("*** Users CRUD routes disabled because DB_INIT=0 ***")


@app.get("/", response_class=HTMLResponse, tags=["meta"])
async def splash_screen():
    """Splash screen with application startup info."""
    uptime_seconds = ( time.perf_counter() - startup_time ) if startup_time else 0 # The GitHub ChatBot likes to put in saferty checks.
    startup_iso = startup_time if startup_time else "Unknown"

    # why is this duplicated in splash_rioute.py?  
    # ToDo: move to a common module for splash screen and health check. Especially the CSS. 

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{SPLASH_SCREEN}</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                margin: 0;
                padding: 0;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                color: white;
                text-shadow: 0 2px 4px rgba(0,0,0,0.3);
            }}
            .splash-container {{
                text-align: center;
                padding: 40px;
                background: rgba(0,0,0,0.2);
                border-radius: 10px;
                backdrop-filter: blur(10px);
            }}
            h1 {{
                margin: 0;
                font-size: 3em;
                margin-bottom: 20px;
            }}
            .app-info {{
                margin: 20px 0;
                line-height: 1.8;
            }}
            .info-row {{
                display: flex;
                justify-content: center;
                gap: 20px;
                margin: 10px 0;
            }}
            .label {{
                font-weight: bold;
                min-width: 120px;
            }}
            .value {{
                text-align: left;
            }}
            .navigation {{
                margin-top: 30px;
            }}
            a {{
                display: inline-block;
                margin: 10px;
                padding: 10px 20px;
                background: rgba(255,255,255,0.2);
                color: white;
                text-decoration: none;
                border-radius: 5px;
                transition: background 0.3s;
            }}
            a:hover {{
                background: rgba(255,255,255,0.3);
            }}
        </style>
    </head>
    <body>
        <div class="splash-container">
            <h1>🚀 {SPLASH_SCREEN}</h1>
            <div class="app-info">
                <div class="info-row">
                    <span class="label">Application:</span>
                    <span class="value">{settings.APP_NAME} v{settings.VERSION}</span>
                </div>
                <div class="info-row">
                    <span class="label">Started:</span>
                    <span class="value">{startup_iso}</span>
                </div>
                <div class="info-row">
                    <span class="label">Uptime:</span>
                    <span class="value">{uptime_seconds:.1f} seconds</span>
                </div>
                <div class="info-row">
                    <span class="label">DB Mode:</span>
                    <span class="value">{"Enabled" if DB_ROUTER_ENABLED else "Disabled (No DB)"}</span>
                </div>
            </div>
            <div class="navigation">
                <a href="/docs">📖 API Docs</a>
                <a href="/health">💚 Health Check</a>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content


@app.get("/health", tags=["meta"])
async def health():
    return {
        "status": "ok",
        "version": settings.VERSION,
        "connected": True,
        "connected_at " : f"connected:{datetime.timestamp(datetime.now( ))}"
#  old        "connected_at": datetime.utcnow().isoformat() + "Z", # looking for a current datestamp interface...
    }
# end 
