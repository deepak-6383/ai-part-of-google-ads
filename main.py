import os
import json
from typing import Optional
from urllib.parse import urlencode
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
 
app = FastAPI(title="Google OAuth Test Server")
 
# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
# OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")
GOOGLE_AUTH_URI = os.getenv("GOOGLE_AUTH_URI")
GOOGLE_TOKEN_URI = os.getenv("GOOGLE_TOKEN_URI")
 
# In-memory storage for testing (don't use in production)
user_tokens = {}
 
 
@app.get("/", response_class=HTMLResponse)
async def home():
    """Home page with login button"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Google OAuth Test</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            }
            .container {
                text-align: center;
                background: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            }
            h1 { color: #333; margin: 0; }
            p { color: #666; margin: 10px 0 30px 0; }
            .button {
                display: inline-block;
                padding: 12px 30px;
                background: #4285f4;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                font-weight: 600;
                transition: background 0.3s;
            }
            .button:hover { background: #1f71e8; }
            .info {
                margin-top: 30px;
                text-align: left;
                background: #f5f5f5;
                padding: 20px;
                border-radius: 5px;
                font-size: 14px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔐 Google OAuth Test</h1>
            <p>Test the complete OAuth flow with your Google credentials</p>
            <a href="/auth/google/login" class="button">Login with Google</a>
           
            <div class="info">
                <strong>Available Endpoints:</strong>
                <ul>
                    <li><code>GET /</code> - This page</li>
                    <li><code>GET /auth/google/login</code> - Start OAuth flow</li>
                    <li><code>GET /auth/google/callback</code> - OAuth callback</li>
                    <li><code>GET /user/profile</code> - Get user profile (requires login)</li>
                    <li><code>GET /status</code> - Check server status</li>
                </ul>
            </div>
        </div>
    </body>
    </html>
    """
 
 
@app.get("/status")
async def status():
    """Check server and OAuth configuration status"""
    config_valid = all([
        GOOGLE_CLIENT_ID,
        GOOGLE_CLIENT_SECRET,
        GOOGLE_REDIRECT_URI,
        GOOGLE_TOKEN_URI,
        GOOGLE_AUTH_URI
    ])
   
    return {
        "status": "✅ Server running",
        "oauth_configured": config_valid,
        "config": {
            "client_id": GOOGLE_CLIENT_ID[:30] + "..." if GOOGLE_CLIENT_ID else None,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "auth_uri": GOOGLE_AUTH_URI,
            "token_uri": GOOGLE_TOKEN_URI,
        },
        "logged_in_users": len(user_tokens),
    }
 
 
@app.get("/auth/google/login")
async def google_login():
    """Return Google OAuth authorization URL as JSON"""
   
    if not all([GOOGLE_CLIENT_ID, GOOGLE_REDIRECT_URI, GOOGLE_AUTH_URI]):
        raise HTTPException(status_code=500, detail="OAuth configuration missing")
   
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "https://www.googleapis.com/auth/adwords",
        "access_type": "offline",
        "prompt": "consent"
    }
   
    auth_url = f"{GOOGLE_AUTH_URI}?{urlencode(params)}"
   
    return {
        "status": "success",
        "message": "Google OAuth Authorization URL Generated",
        "authorization_url": auth_url,
        "instructions": {
            "step_1": "Copy the authorization_url above",
            "step_2": "Open it in your browser (or click the link below)",
            "step_3": "Login with your Google account",
            "step_4": "Grant the requested permissions",
            "step_5": "You will be redirected with an authorization code",
            "step_6": "Go to /auth/google/callback?code=YOUR_CODE to exchange it for tokens"
        },
        "browser_link": f"<a href='{auth_url}' target='_blank'>Click here to login with Google</a>",
        "configuration": {
            "client_id": GOOGLE_CLIENT_ID[:30] + "...",
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "scope": "openid email profile",
            "auth_uri": GOOGLE_AUTH_URI
        }
    }
 
 
@app.get("/auth/google/callback")
async def google_callback(code: str, state: Optional[str] = None):
    """Handle Google OAuth callback"""
 
    return {
        "status": "success",
        "authorization_code": code,
        "state": state,
        "next_step": f"/auth/google/token-exchange?code={code}"
    }
 
 
@app.get("/auth/google/token-exchange")
async def token_exchange(code: str):
    """Exchange authorization code for access token"""
   
    if not code:
        return HTMLResponse("""
        <html>
        <head><title>❌ Error</title></head>
        <body style="font-family: Arial; padding: 20px; background: #f5f5f5;">
            <div style="max-width: 600px; margin: 50px auto; background: white; padding: 30px; border-radius: 10px;">
                <h2>❌ No Authorization Code</h2>
                <p>Authorization code is required to exchange for tokens.</p>
                <a href="/" style="display: inline-block; padding: 10px 20px; background: #4285f4; color: white; text-decoration: none; border-radius: 5px;">← Home</a>
            </div>
        </body>
        </html>
        """)
   
    try:
        # Exchange code for token
        token_data = exchange_code_for_token(code)
       
        if not token_data:
            raise Exception("Failed to exchange code for token")
       
        # Store token (in production, use secure storage)
        user_id = token_data.get("id_token", "user_" + code[:10])
        user_tokens[user_id] = token_data
       
        # Display success page
        access_token = token_data.get("access_token", "")
        refresh_token = token_data.get("refresh_token", "")
        id_token = token_data.get("id_token", "")
       
        return HTMLResponse(f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>✅ Token Exchange Successful</title>
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    padding: 20px;
                    background: #f5f5f5;
                }}
                .success {{
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    max-width: 700px;
                    margin: 20px auto;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .success h1 {{ color: #22c55e; margin: 0; }}
                .token-box {{
                    background: #1e1e1e;
                    color: #00ff00;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 15px 0;
                    font-family: monospace;
                    font-size: 11px;
                    overflow-x: auto;
                    word-break: break-all;
                    line-height: 1.4;
                }}
                .token-label {{
                    font-weight: bold;
                    color: #333;
                    margin: 15px 0 5px 0;
                }}
                .info-box {{
                    background: #e8f5e9;
                    border-left: 4px solid #4caf50;
                    padding: 12px;
                    margin: 15px 0;
                    border-radius: 4px;
                    font-size: 13px;
                }}
                .button {{
                    display: inline-block;
                    padding: 10px 20px;
                    background: #4285f4;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-right: 10px;
                    margin-top: 20px;
                }}
                .button-secondary {{
                    background: #666;
                }}
            </style>
        </head>
        <body>
            <div class="success">
                <h1>✅ Token Exchange Successful!</h1>
                <p>Your authorization code has been exchanged for tokens. Here's what you received:</p>
               
                <div class="token-label">📋 Access Token (first 60 chars):</div>
                <div class="token-box">{access_token}...<br><span style="color: #888;">({len(token_data.get('access_token', ''))} total chars)</span></div>
               
                <div class="token-label">🔑 Refresh Token (FULL):</div>
                <div class="token-box">{refresh_token}<br><span style="color: #888;">({len(token_data.get('refresh_token', ''))} total chars)</span>
</div>
               
                <div class="token-label">🎫 ID Token (first 60 chars):</div>
                <div class="token-box">{id_token}...<br><span style="color: #888;">({len(token_data.get('id_token', ''))} total chars)</span></div>
               
                <div class="token-label">⏰ Other Info:</div>
                <div class="token-box">
                    <strong>Token Type:</strong> {token_data.get('token_type', 'Bearer')}<br>
                    <strong>Expires In:</strong> {token_data.get('expires_in', 'N/A')} seconds<br>
                    <strong>Scope:</strong> {token_data.get('scope', 'N/A')}
                </div>
               
                <div class="info-box">
                    💾 <strong>Tokens stored in session:</strong> Logged-in users: {len(user_tokens)}
                </div>
               
                <p style="margin-top: 30px;">
                    <a href="/user/profile" class="button">👤 View Profile</a>
                    <a href="/" class="button button-secondary">← Home</a>
                </p>
               
                <hr style="margin-top: 30px; border: none; border-top: 1px solid #ddd;">
                <p style="color: #666; font-size: 12px;">
                    <strong>⚠️ Security Note:</strong> In production, tokens should be stored securely and never exposed in HTML or logs. This is for testing only.
                </p>
            </div>
        </body>
        </html>
        """)
       
    except Exception as e:
        print(f"Error: {e}")
        return HTMLResponse(f"""
        <html>
        <head><title>❌ Token Exchange Failed</title></head>
        <body style="font-family: Arial; padding: 20px; background: #f5f5f5;">
            <div style="max-width: 600px; margin: 50px auto; background: white; padding: 30px; border-radius: 10px;">
                <h2>❌ Token Exchange Failed</h2>
                <p><strong>Error:</strong> {str(e)}</p>
                <p>This could mean:</p>
                <ul>
                    <li>Authorization code has expired</li>
                    <li>OAuth credentials in .env are incorrect</li>
                    <li>Redirect URI doesn't match Google Console settings</li>
                </ul>
                <a href="/" style="display: inline-block; padding: 10px 20px; background: #4285f4; color: white; text-decoration: none; border-radius: 5px;">← Try Again</a>
            </div>
        </body>
        </html>
        """, status_code=400)
 
 
@app.get("/user/profile")
async def user_profile():
    """Get user profile (simulated)"""
   
    if not user_tokens:
        return HTMLResponse("""
        <html>
        <body style="font-family: Arial; padding: 20px;">
            <h2>⚠️ Not Logged In</h2>
            <p>Please <a href="/auth/google/login">login</a> first.</p>
        </body>
        </html>
        """)
   
    # Get first user token (for testing)
    token_data = list(user_tokens.values())[0]
   
    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>User Profile</title>
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                padding: 20px;
                background: #f5f5f5;
            }}
            .profile {{
                background: white;
                padding: 30px;
                border-radius: 10px;
                max-width: 600px;
                margin: 20px auto;
            }}
            .token-info {{
                background: #f0f0f0;
                padding: 15px;
                border-radius: 5px;
                margin: 10px 0;
                word-break: break-all;
                font-family: monospace;
                font-size: 11px;
            }}
            .button {{
                display: inline-block;
                padding: 10px 20px;
                background: #4285f4;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                margin-top: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="profile">
            <h1>👤 User Profile</h1>
            <p>Logged-in users: {len(user_tokens)}</p>
           
            <h3>Token Information:</h3>
            <div class="token-info">
                <strong>Token Type:</strong> {token_data.get('token_type', 'N/A')}<br>
                <strong>Expires In:</strong> {token_data.get('expires_in', 'N/A')} seconds<br>
                <strong>Scopes:</strong> {token_data.get('scope', 'N/A')}<br>
            </div>
           
            <h3>Full Token Response:</h3>
            <div class="token-info">
                {json.dumps(token_data, indent=2)}
            </div>
           
            <a href="/" class="button">← Home</a>
        </div>
    </body>
    </html>
    """)
 
 
def exchange_code_for_token(code: str):
    """Exchange authorization code for access token"""
    try:
        payload = {
            "code": code,
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code"
        }
       
        response = requests.post(GOOGLE_TOKEN_URI, data=payload, timeout=10)
       
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Token exchange error: {response.status_code} - {response.text}")
            return None
           
    except Exception as e:
        print(f"Exception during token exchange: {e}")
        return None
 
 
if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting FastAPI OAuth Test Server...")
    print("📍 Open http://localhost:8000 in your browser")
    uvicorn.run(app, host="0.0.0.0", port=8000)
 