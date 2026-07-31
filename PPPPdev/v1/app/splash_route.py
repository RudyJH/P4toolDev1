
""" So for each rounte in main.py, we have a separate file/module to handle it ?? . 
    
    """
@app.get("/", response_class=HTMLResponse, tags=["meta"])
async def splash_screen():
    """Default Startup Splash screen with application startup info.
    
    Returns:
        HTMLResponse: A simple HTML page with application info and navigation links.

        ToDo: decompose the HTML into a template and common style sheets for easier maintenance and customization.
        
    """
    uptime_seconds = (datetime.utcnow() - startup_time).total_seconds() if startup_time else 0
    startup_iso = startup_time.isoformat() + "Z" if startup_time else "Unknown"
    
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
