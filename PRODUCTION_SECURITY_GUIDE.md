# Production Security Guide: Beyond CORS

## Understanding CORS Limitations

### What CORS Does ✅
- **Browser-level protection**: Prevents malicious websites from making unauthorized requests via user's browser
- **Origin validation**: Ensures only your frontend domain can make requests
- **Credential protection**: Prevents cookie/token theft by unauthorized domains

### What CORS Does NOT Do ❌
- **Does NOT authenticate users** - Anyone can still call your API directly
- **Does NOT prevent direct attacks** - cURL, Postman, scripts bypass CORS entirely
- **Does NOT stop hackers** - CORS only works in browsers
- **Does NOT validate request legitimacy** - Only checks the origin domain

## Multi-Layer Security Architecture

```
Layer 1: CORS (Browser Protection)
    ↓
Layer 2: Authentication (JWT Tokens)
    ↓
Layer 3: Authorization (Role-Based Access Control)
    ↓
Layer 4: Rate Limiting (Prevent Abuse)
    ↓
Layer 5: Input Validation (Prevent Injection)
    ↓
Layer 6: Monitoring & Logging (Detect Attacks)
```

## Production CORS Configuration

### Development (.env)
```env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Production (.env.production)
```env
# Only allow your actual production domain
CORS_ORIGINS=https://yourapp.com,https://www.yourapp.com

# If you have multiple subdomains
CORS_ORIGINS=https://app.yourapp.com,https://admin.yourapp.com

# NEVER use * in production
# CORS_ORIGINS=*  ❌ DANGEROUS - allows any website
```

## Security Layers Explained

### Layer 1: CORS (Already Implemented)

**Purpose**: Prevent unauthorized websites from accessing your API via browsers

**Current Implementation**:
```python
# backend/app/__init__.py
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],  # Specific domains only
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "expose_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True,
            "max_age": 3600
        }
    }
)
```

**Attack Scenario CORS Prevents**:
```
Attacker creates https://evil.com with JavaScript:
fetch('https://yourapi.com/api/v1/users', {
  credentials: 'include'  // Try to steal user's session
})

Result: Browser blocks the request because evil.com is not in CORS_ORIGINS
```

**Attack Scenario CORS Does NOT Prevent**:
```bash
# Hacker's script (no browser, no CORS)
curl -X POST https://yourapi.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"password123"}'

Result: Request goes through - CORS doesn't apply to non-browser requests
```

### Layer 2: Authentication (JWT - Already Implemented)

**Purpose**: Verify the user is who they claim to be

**Current Implementation**:
```python
# backend/app/auth/__init__.py
@jwt_required()
def protected_endpoint():
    current_user = get_jwt_identity()
    # Only authenticated users can access
```

**How It Works**:
1. User logs in with valid credentials
2. Server generates JWT token
3. Frontend stores token (localStorage/cookie)
4. Every request includes: `Authorization: Bearer <token>`
5. Server validates token before processing request

**Protection**: Even if attacker bypasses CORS, they need a valid JWT token

### Layer 3: Authorization (RBAC - Already Implemented)

**Purpose**: Verify the user has permission to perform the action

**Current Implementation**:
```python
# backend/app/auth/__init__.py
@role_required(roles=['admin'])
def admin_only_endpoint():
    # Only users with 'admin' role can access
```

**Protection**: Even authenticated users can only access what their role permits

### Layer 4: Rate Limiting (Already Implemented)

**Purpose**: Prevent brute force attacks and API abuse

**Current Implementation**:
```python
# backend/app/config.py
RATELIMIT_DEFAULT = '200 per day;50 per hour;10 per minute'
```

**Protection**: Limits how many requests a user/IP can make
- Prevents password brute force attacks
- Prevents API abuse/DoS
- Slows down automated attacks

### Layer 5: Input Validation (Already Implemented)

**Purpose**: Prevent SQL injection, XSS, and malicious input

**Current Implementation**:
```python
# backend/app/schemas/
# Using Marshmallow for validation
class UserLoginSchema(BaseSchema):
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=8))
```

**Protection**: Rejects malicious or malformed input before processing

### Layer 6: Security Headers (Already Implemented)

**Purpose**: Additional browser-level protections

**Current Implementation**:
```python
# backend/app/config.py
SECURE_HEADERS = {
    'default-src': ["'self'"],
    'script-src': ["'self'", "'unsafe-inline'", "'unsafe-eval'"],
    # ... Content Security Policy headers
}
```

## Additional Production Security Measures

### 1. HTTPS Only (Required in Production)

```python
# backend/app/config.py - ProductionConfig
class ProductionConfig(Config):
    SESSION_COOKIE_SECURE = True  # Only send cookies over HTTPS
    SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
```

**Frontend**: Always use `https://` in production
```typescript
// frontend/src/api.ts
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "https://api.yourapp.com/api/v1",
  withCredentials: true  // Send cookies with requests
});
```

### 2. Environment-Specific CORS

Create separate `.env` files:

**`.env.development`**:
```env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
FLASK_ENV=development
FLASK_DEBUG=True
```

**`.env.production`**:
```env
CORS_ORIGINS=https://yourapp.com
FLASK_ENV=production
FLASK_DEBUG=False
JWT_SECRET_KEY=<strong-random-secret>
SECRET_KEY=<strong-random-secret>
```

### 3. Token Security Best Practices

```typescript
// frontend/src/auth.ts
export function saveAuth(token: string, user: any) {
  // Option 1: localStorage (current - vulnerable to XSS)
  localStorage.setItem(TOKEN_KEY, token);
  
  // Option 2: httpOnly cookie (more secure - set by backend)
  // Token stored in cookie, JavaScript can't access it
  // Backend sets: Set-Cookie: token=xxx; HttpOnly; Secure; SameSite=Strict
}
```

**Recommendation**: Use httpOnly cookies for production

### 4. Request Origin Verification

Add additional verification beyond CORS:

```python
# backend/app/middleware/origin_verification.py
from flask import request, abort

def verify_request_origin():
    """Additional origin verification beyond CORS"""
    origin = request.headers.get('Origin')
    referer = request.headers.get('Referer')
    
    allowed_origins = current_app.config['CORS_ORIGINS']
    
    # For non-browser requests (no Origin header), require API key
    if not origin and not referer:
        api_key = request.headers.get('X-API-Key')
        if not api_key or not verify_api_key(api_key):
            abort(403, 'API key required for non-browser requests')
    
    return True
```

### 5. IP-Based Rate Limiting

```python
# backend/app/middleware/rate_limiting/__init__.py
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,  # Rate limit by IP
    default_limits=["200 per day", "50 per hour"],
    storage_uri=os.getenv('REDIS_URL', 'memory://')
)

# Stricter limits for sensitive endpoints
@limiter.limit("5 per minute")
@api.route('/auth/login')
def login():
    # Only 5 login attempts per minute per IP
    pass
```

### 6. Request Fingerprinting

Detect suspicious patterns:

```python
# backend/app/middleware/fingerprinting.py
def detect_suspicious_request():
    """Detect automated/bot requests"""
    user_agent = request.headers.get('User-Agent', '')
    
    # Flag suspicious patterns
    suspicious_patterns = [
        'curl', 'wget', 'python-requests', 'bot', 'crawler',
        'scanner', 'scraper'
    ]
    
    if any(pattern in user_agent.lower() for pattern in suspicious_patterns):
        # Log suspicious request
        current_app.logger.warning(
            f"Suspicious request from {request.remote_addr}: {user_agent}"
        )
        # Optionally: require CAPTCHA or additional verification
```

### 7. Monitoring & Alerting

```python
# backend/app/middleware/monitoring.py
def log_security_event(event_type, details):
    """Log security events for monitoring"""
    security_logger.warning({
        'event': event_type,
        'ip': request.remote_addr,
        'user_agent': request.headers.get('User-Agent'),
        'endpoint': request.endpoint,
        'details': details,
        'timestamp': datetime.utcnow()
    })
    
    # Alert on suspicious patterns
    if is_attack_pattern(event_type, details):
        send_security_alert(event_type, details)
```

## Real-World Attack Scenarios & Defenses

### Scenario 1: Brute Force Login Attack

**Attack**:
```bash
# Hacker tries 1000 passwords
for password in password_list:
    curl -X POST https://yourapi.com/api/v1/auth/login \
      -d '{"email":"admin@test.com","password":"'$password'"}'
```

**Defense**:
- ✅ Rate limiting: Max 5 login attempts per minute
- ✅ Account lockout: Lock account after 10 failed attempts
- ✅ CAPTCHA: Require after 3 failed attempts
- ✅ Monitoring: Alert on multiple failed logins

### Scenario 2: Stolen Token Attack

**Attack**:
```bash
# Hacker steals JWT token (XSS, network sniffing)
curl -X GET https://yourapi.com/api/v1/users \
  -H "Authorization: Bearer <stolen-token>"
```

**Defense**:
- ✅ Short token expiry: 15-60 minutes
- ✅ Token refresh mechanism
- ✅ Token blacklist on logout
- ✅ IP binding: Token only valid from original IP
- ✅ Device fingerprinting

### Scenario 3: API Scraping/Abuse

**Attack**:
```python
# Hacker scrapes all user data
for user_id in range(1, 10000):
    requests.get(f'https://yourapi.com/api/v1/users/{user_id}')
```

**Defense**:
- ✅ Rate limiting: Max 50 requests per hour
- ✅ Authorization: Only access your own data
- ✅ Pagination limits: Max 100 records per request
- ✅ Monitoring: Alert on sequential ID access patterns

### Scenario 4: Cross-Site Request Forgery (CSRF)

**Attack**:
```html
<!-- Malicious site tricks user into making request -->
<img src="https://yourapi.com/api/v1/users/delete?id=123">
```

**Defense**:
- ✅ CORS: Blocks cross-origin requests
- ✅ CSRF tokens: Require token for state-changing operations
- ✅ SameSite cookies: Prevent cookie sending from other sites
- ✅ Verify Content-Type: Reject simple form submissions

## Production Deployment Checklist

### Backend Configuration

- [ ] Set `CORS_ORIGINS` to specific production domain(s)
- [ ] Change `JWT_SECRET_KEY` to strong random value
- [ ] Change `SECRET_KEY` to strong random value
- [ ] Set `FLASK_DEBUG=False`
- [ ] Set `FLASK_ENV=production`
- [ ] Enable HTTPS only
- [ ] Configure Redis for rate limiting
- [ ] Set up logging and monitoring
- [ ] Configure security headers
- [ ] Enable rate limiting on all endpoints
- [ ] Set short JWT expiry times
- [ ] Implement token refresh mechanism

### Frontend Configuration

- [ ] Update `VITE_API_BASE_URL` to production API URL (https)
- [ ] Use `https://` for all API calls
- [ ] Implement token refresh logic
- [ ] Add request retry logic
- [ ] Implement proper error handling
- [ ] Add loading states
- [ ] Sanitize user input
- [ ] Implement CSRF protection if using cookies

### Infrastructure

- [ ] Use HTTPS/TLS certificates (Let's Encrypt)
- [ ] Set up WAF (Web Application Firewall)
- [ ] Configure DDoS protection (Cloudflare, AWS Shield)
- [ ] Set up intrusion detection
- [ ] Configure backup and disaster recovery
- [ ] Set up monitoring and alerting
- [ ] Regular security audits
- [ ] Keep dependencies updated

## Summary: Legitimate Users vs Hackers

### How to Differentiate

| Security Layer | Legitimate User | Hacker |
|----------------|----------------|---------|
| **CORS** | Request from yourapp.com ✅ | Request from evil.com ❌ |
| **Authentication** | Has valid JWT token ✅ | No token or invalid token ❌ |
| **Authorization** | Has required role ✅ | Wrong role or no role ❌ |
| **Rate Limiting** | Normal usage pattern ✅ | Excessive requests ❌ |
| **Input Validation** | Valid data format ✅ | Malicious/malformed data ❌ |
| **Behavior** | Human-like patterns ✅ | Automated/bot patterns ❌ |
| **IP Reputation** | Clean IP ✅ | Known malicious IP ❌ |

### Key Principle

**Defense in Depth**: No single layer is perfect. Use multiple layers so if one fails, others still protect you.

```
CORS fails (direct API call)
    ↓
Authentication catches it (no valid token)
    ↓
If they steal a token, authorization limits damage (role restrictions)
    ↓
If they have valid credentials, rate limiting prevents abuse
    ↓
Monitoring detects and alerts on suspicious patterns
```

## Next Steps

1. **Review current security settings** in `.env`
2. **Plan production domain** and update CORS accordingly
3. **Implement additional layers** as needed (CAPTCHA, IP blocking, etc.)
4. **Set up monitoring** and alerting
5. **Regular security audits** and penetration testing
