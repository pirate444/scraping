from flask import Flask, render_template_string, request, session, redirect, url_for, jsonify
from datetime import datetime, timedelta
import secrets
import time
import hashlib
from collections import defaultdict
from functools import wraps

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Configuration for scraper detection
RATE_LIMIT_REQUESTS = 10  # Max requests per window
RATE_LIMIT_WINDOW = 60  # Time window in seconds
SUSPICIOUS_THRESHOLD = 3  # Number of violations before blocking
CHALLENGE_TIMEOUT = 30  # JavaScript challenge timeout

# Storage for tracking suspicious activity
request_tracker = defaultdict(list)
blocked_ips = {}
challenge_tokens = {}

# Simulated user database
users_db = {
    "admin": {"password": "admin123", "role": "admin"},
    "user": {"password": "user123", "role": "user"}
}

# Simulated sensitive data
sensitive_data = [
    {"id": 1, "title": "Confidential Report Q1", "content": "Financial data for Q1 2025"},
    {"id": 2, "title": "Customer Database", "content": "Sensitive customer information"},
    {"id": 3, "title": "API Keys Repository", "content": "Internal API keys and secrets"},
    {"id": 4, "title": "Strategic Plans", "content": "Company strategy for 2025-2026"}
]

def is_ip_blocked(ip):
    """Check if IP is currently blocked"""
    if ip in blocked_ips:
        unblock_time = blocked_ips[ip]
        if datetime.now() < unblock_time:
            return True
        else:
            del blocked_ips[ip]
    return False

def block_ip(ip, duration_minutes=15):
    """Block an IP address for specified duration"""
    blocked_ips[ip] = datetime.now() + timedelta(minutes=duration_minutes)

def detect_scraper_behavior(ip):
    """Analyze request patterns to detect scraper behavior"""
    now = time.time()
    
    # Clean old requests outside the time window
    request_tracker[ip] = [
        req_time for req_time in request_tracker[ip] 
        if now - req_time < RATE_LIMIT_WINDOW
    ]
    
    # Add current request
    request_tracker[ip].append(now)
    
    # Check for suspicious patterns
    recent_requests = len(request_tracker[ip])
    
    # Pattern 1: Rate limiting - too many requests in short time
    if recent_requests > RATE_LIMIT_REQUESTS:
        return True, "rate_limit"
    
    # Pattern 2: Too fast - requests within 1 second
    if len(request_tracker[ip]) >= 2:
        time_diff = request_tracker[ip][-1] - request_tracker[ip][-2]
        if time_diff < 1:
            return True, "too_fast"
    
    return False, None

def check_user_agent():
    """Check for missing or suspicious User-Agent"""
    user_agent = request.headers.get('User-Agent', '')
    
    # Missing User-Agent
    if not user_agent:
        return True, "missing_user_agent"
    
    # Common scraper signatures
    scraper_keywords = ['bot', 'scraper', 'crawler', 'spider', 'python-requests', 'curl', 'wget']
    if any(keyword in user_agent.lower() for keyword in scraper_keywords):
        return True, "scraper_user_agent"
    
    return False, None

def check_headers():
    """Check for missing common browser headers"""
    required_headers = ['Accept', 'Accept-Language', 'Accept-Encoding']
    missing_headers = [h for h in required_headers if h not in request.headers]
    
    if missing_headers:
        return True, missing_headers
    
    return False, None

def generate_challenge_token():
    """Generate a unique challenge token"""
    token = secrets.token_urlsafe(32)
    challenge_tokens[token] = time.time()
    return token

def verify_challenge_token(token):
    """Verify if challenge token is valid and not expired"""
    if token not in challenge_tokens:
        return False
    
    token_time = challenge_tokens[token]
    if time.time() - token_time > CHALLENGE_TIMEOUT:
        del challenge_tokens[token]
        return False
    
    del challenge_tokens[token]
    return True

def anti_scraper_check(f):
    """Decorator to protect routes from scrapers"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        ip = request.remote_addr
        
        # Check if IP is blocked
        if is_ip_blocked(ip):
            return render_template_string(BLOCKED_TEMPLATE), 403
        
        # Detect scraper behavior
        is_suspicious, reason = detect_scraper_behavior(ip)
        if is_suspicious:
            session['violations'] = session.get('violations', 0) + 1
            
            if session['violations'] >= SUSPICIOUS_THRESHOLD:
                block_ip(ip)
                return render_template_string(BLOCKED_TEMPLATE), 403
            
            # Issue JavaScript challenge
            challenge_token = generate_challenge_token()
            return render_template_string(CHALLENGE_TEMPLATE, token=challenge_token), 403
        
        # Check User-Agent
        suspicious_ua, ua_reason = check_user_agent()
        if suspicious_ua:
            session['violations'] = session.get('violations', 0) + 1
            if session['violations'] >= SUSPICIOUS_THRESHOLD:
                block_ip(ip)
                return render_template_string(BLOCKED_TEMPLATE), 403
        
        # Check headers
        suspicious_headers, missing = check_headers()
        if suspicious_headers:
            session['violations'] = session.get('violations', 0) + 1
        
        return f(*args, **kwargs)
    
    return decorated_function

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Templates
BASE_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { 
            max-width: 1200px; 
            margin: 0 auto; 
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }
        nav { 
            background: #2d3748; 
            padding: 15px 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        nav a { 
            color: white; 
            text-decoration: none; 
            margin: 0 15px;
            font-weight: 500;
            transition: color 0.3s;
        }
        nav a:hover { color: #667eea; }
        .content { padding: 40px; }
        h1 { color: #2d3748; margin-bottom: 20px; }
        h2 { color: #4a5568; margin-top: 20px; margin-bottom: 10px; }
        .card { 
            background: #f7fafc; 
            padding: 20px; 
            margin: 15px 0; 
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        .btn { 
            background: #667eea; 
            color: white; 
            padding: 12px 24px; 
            border: none; 
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            transition: background 0.3s;
        }
        .btn:hover { background: #5568d3; }
        .form-group { margin: 15px 0; }
        .form-group label { 
            display: block; 
            margin-bottom: 5px; 
            color: #2d3748;
            font-weight: 500;
        }
        .form-group input { 
            width: 100%; 
            padding: 10px; 
            border: 2px solid #e2e8f0;
            border-radius: 5px;
            font-size: 16px;
        }
        .alert { 
            padding: 15px; 
            margin: 15px 0; 
            border-radius: 5px;
        }
        .alert-success { background: #c6f6d5; color: #22543d; }
        .alert-danger { background: #fed7d7; color: #742a2a; }
        .user-info { color: white; font-size: 14px; }
        ul { margin-left: 20px; margin-top: 10px; }
        li { margin: 5px 0; }
        p { margin: 10px 0; line-height: 1.6; }
        small { color: #718096; }
    </style>
    <script>
        // JavaScript challenge to verify human interaction
        window.onload = function() {
            // Set a cookie to indicate JavaScript is enabled
            document.cookie = "js_enabled=true; path=/";
            
            // Track mouse movements
            let mouseMovements = 0;
            document.addEventListener('mousemove', function() {
                mouseMovements++;
                if (typeof(Storage) !== "undefined") {
                    sessionStorage.setItem('mouse_movements', mouseMovements);
                }
            });
            
            // Track time on page
            let startTime = Date.now();
            window.addEventListener('beforeunload', function() {
                let timeSpent = Date.now() - startTime;
                if (typeof(Storage) !== "undefined") {
                    sessionStorage.setItem('time_on_page', timeSpent);
                }
            });
        };
    </script>
</head>
<body>
    <div class="container">
        {% if show_nav %}
        <nav>
            <div>
                <a href="{{ url_for('index') }}">Home</a>
                {% if session.get('username') %}
                <a href="{{ url_for('dashboard') }}">Dashboard</a>
                <a href="{{ url_for('documents') }}">Documents</a>
                <a href="{{ url_for('profile') }}">Profile</a>
                {% endif %}
            </div>
            <div class="user-info">
                {% if session.get('username') %}
                    Logged in as: {{ session.get('username') }} | <a href="{{ url_for('logout') }}">Logout</a>
                {% else %}
                    <a href="{{ url_for('login') }}">Login</a>
                {% endif %}
            </div>
        </nav>
        {% endif %}
        <div class="content">
            {{ content|safe }}
        </div>
    </div>
</body>
</html>
'''

CHALLENGE_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Security Check</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            display: flex; 
            justify-content: center; 
            align-items: center; 
            height: 100vh; 
            background: #f5f5f5;
        }
        .challenge-box { 
            background: white; 
            padding: 40px; 
            border-radius: 10px; 
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            text-align: center;
        }
        #verifyBtn { 
            background: #667eea; 
            color: white; 
            padding: 12px 30px; 
            border: none; 
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="challenge-box">
        <h2>⚠️ Security Verification Required</h2>
        <p>Please verify you are human to continue.</p>
        <button id="verifyBtn" onclick="verify()">I'm Human</button>
    </div>
    <script>
        function verify() {
            // Redirect with challenge token
            window.location.href = '/verify?token={{ token }}';
        }
    </script>
</body>
</html>
'''

BLOCKED_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Access Blocked</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            display: flex; 
            justify-content: center; 
            align-items: center; 
            height: 100vh; 
            background: #fee;
        }
        .blocked-box { 
            background: white; 
            padding: 40px; 
            border-radius: 10px; 
            box-shadow: 0 5px 20px rgba(0,0,0,0.2);
            text-align: center;
            border: 3px solid #e53e3e;
        }
        h1 { color: #e53e3e; }
    </style>
</head>
<body>
    <div class="blocked-box">
        <h1>🚫 Access Blocked</h1>
        <p>Your IP address has been temporarily blocked due to suspicious activity.</p>
        <p>Reason: Automated scraping detected</p>
        <p>Please try again later.</p>
    </div>
</body>
</html>
'''

@app.route('/')
@anti_scraper_check
def index():
    content = '''
        <h1>Welcome to SecureData Portal</h1>
        <div class="card">
            <h2>About Our Platform</h2>
            <p>This is a secure data portal with advanced anti-scraping protection mechanisms.</p>
            <p>Features include:</p>
            <ul>
                <li>Rate limiting and behavioral analysis</li>
                <li>JavaScript challenges for bot detection</li>
                <li>User-Agent and header validation</li>
                <li>Automatic IP blocking for suspicious activity</li>
            </ul>
        </div>
    '''
    
    if not session.get('username'):
        content += '''
        <div class="card">
            <p>Please <a href="''' + url_for('login') + '''">login</a> to access sensitive documents.</p>
        </div>
        '''
    
    return render_template_string(BASE_TEMPLATE, title="Home", show_nav=True, content=content)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in users_db and users_db[username]['password'] == password:
            session['username'] = username
            session['role'] = users_db[username]['role']
            session['violations'] = 0  # Reset violations on successful login
            return redirect(url_for('dashboard'))
        else:
            content = '''
                <h1>Login</h1>
                <div class="alert alert-danger">Invalid credentials!</div>
                <form method="POST">
                    <div class="form-group">
                        <label>Username:</label>
                        <input type="text" name="username" required>
                    </div>
                    <div class="form-group">
                        <label>Password:</label>
                        <input type="password" name="password" required>
                    </div>
                    <button type="submit" class="btn">Login</button>
                </form>
                <p style="margin-top: 20px;">Test credentials: admin/admin123 or user/user123</p>
            '''
            return render_template_string(BASE_TEMPLATE, title="Login", show_nav=True, content=content)
    
    content = '''
        <h1>Login</h1>
        <form method="POST">
            <div class="form-group">
                <label>Username:</label>
                <input type="text" name="username" required>
            </div>
            <div class="form-group">
                <label>Password:</label>
                <input type="password" name="password" required>
            </div>
            <button type="submit" class="btn">Login</button>
        </form>
        <p style="margin-top: 20px;">Test credentials: admin/admin123 or user/user123</p>
    '''
    return render_template_string(BASE_TEMPLATE, title="Login", show_nav=True, content=content)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
@anti_scraper_check
def dashboard():
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    username = session.get('username', 'User')
    role = session.get('role', 'user')
    
    content = f'''
        <h1>Dashboard</h1>
        <div class="alert alert-success">
            Welcome back, {username}!
        </div>
        <div class="card">
            <h2>Quick Stats</h2>
            <p>Total Documents: 4</p>
            <p>Your Role: {role}</p>
            <p>Last Login: {now}</p>
        </div>
        <div class="card">
            <h2>Recent Activity</h2>
            <p>✓ Login successful</p>
            <p>✓ Anti-scraping protection active</p>
            <p>✓ All systems operational</p>
        </div>
    '''
    return render_template_string(BASE_TEMPLATE, title="Dashboard", show_nav=True, content=content)

@app.route('/documents')
@login_required
@anti_scraper_check
def documents():
    content = '''
        <h1>Sensitive Documents</h1>
        <p>This page contains confidential information protected against automated extraction.</p>
    '''
    
    for doc in sensitive_data:
        content += f'''
        <div class="card">
            <h3>{doc['title']}</h3>
            <p>{doc['content']}</p>
            <small>Document ID: {doc['id']}</small>
        </div>
        '''
    
    return render_template_string(BASE_TEMPLATE, title="Documents", show_nav=True, content=content)

@app.route('/profile')
@login_required
@anti_scraper_check
def profile():
    username = session.get('username', 'User')
    role = session.get('role', 'user')
    
    content = f'''
        <h1>User Profile</h1>
        <div class="card">
            <h2>Account Information</h2>
            <p><strong>Username:</strong> {username}</p>
            <p><strong>Role:</strong> {role}</p>
            <p><strong>Account Status:</strong> Active</p>
            <p><strong>Security Level:</strong> High</p>
        </div>
        <div class="card">
            <h2>Security Settings</h2>
            <p>✓ Two-factor authentication: Enabled</p>
            <p>✓ Anti-scraping protection: Active</p>
            <p>✓ Session timeout: 30 minutes</p>
        </div>
    '''
    return render_template_string(BASE_TEMPLATE, title="Profile", show_nav=True, content=content)

@app.route('/verify')
def verify():
    """Verify JavaScript challenge"""
    token = request.args.get('token')
    
    if verify_challenge_token(token):
        # Reset violations on successful challenge
        session['violations'] = 0
        return redirect(url_for('index'))
    else:
        return render_template_string(BLOCKED_TEMPLATE), 403

@app.route('/api/stats')
@login_required
@anti_scraper_check
def api_stats():
    """API endpoint that returns JSON - attractive target for scrapers"""
    return jsonify({
        'total_users': 2,
        'total_documents': len(sensitive_data),
        'security_status': 'protected',
        'anti_scraping': 'enabled'
    })

if __name__ == '__main__':
    print("="*60)
    print("ANTI-SCRAPING WEB APPLICATION")
    print("="*60)
    print("\nTest Credentials:")
    print("  Username: admin | Password: admin123")
    print("  Username: user  | Password: user123")
    print("\nProtection Features:")
    print("  ✓ Rate limiting (10 requests/60s)")
    print("  ✓ User-Agent detection")
    print("  ✓ Header validation")
    print("  ✓ JavaScript challenges")
    print("  ✓ IP blocking after 3 violations")
    print("\nTo test scraper detection, try accessing pages rapidly")
    print("or use tools like curl/requests without proper headers.")
    print("="*60)
    app.run(debug=True, port=5000)