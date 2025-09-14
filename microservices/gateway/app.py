from flask import Flask, jsonify, request, make_response, send_from_directory
import requests
import jwt
import os
from werkzeug.utils import secure_filename

app = Flask(__name__, static_url_path='', static_folder='static')
app.config['SECRET_KEY'] = 'your-secret-key'  # In production, use environment variable

# Service URLs
SERVICES = {
    'users': 'http://localhost:5002',
    'tasks': 'http://localhost:5001',
    'notifications': 'http://localhost:5003'
}

def forward_request(service, path, method='GET', data=None, headers=None, params=None):
    """Forward request to the appropriate service"""
    url = f"{SERVICES[service]}/{path}"
    
    # Remove headers that shouldn't be forwarded
    headers = {k: v for k, v in (headers or {}).items() 
              if k.lower() not in ['host', 'content-length', 'content-encoding']}
    
    # Forward the request
    response = requests.request(
        method=method,
        url=url,
        json=data,
        headers=headers,
        params=params,
        allow_redirects=False
    )
    
    # Return the response
    return (response.content, response.status_code, dict(response.headers))

# Authentication middleware
@app.before_request
def authenticate_request():
    # Skip authentication for login and register endpoints
    if request.path in ['/api/login', '/api/register']:
        return None
        
    # Check for token in headers
    token = None
    if 'x-access-token' in request.headers:
        token = request.headers['x-access-token']
    
    if not token:
        return jsonify({'message': 'Token is missing!'}), 401
    
    try:
        # Verify token
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        request.user_id = data['user_id']
    except:
        return jsonify({'message': 'Token is invalid!'}), 401

# API Routes
@app.route('/api/register', methods=['POST'])
def register():
    response = forward_request('users', 'register', 'POST', request.get_json(), dict(request.headers))
    return make_response(response[0], response[1], response[2].items())

@app.route('/api/login', methods=['POST'])
def login():
    response = forward_request('users', 'login', 'POST', None, 
                             {'Authorization': request.headers.get('Authorization')})
    return make_response(response[0], response[1], response[2].items())

# Task routes
@app.route('/api/tasks', methods=['GET', 'POST'])
def tasks():
    headers = dict(request.headers)
    if hasattr(request, 'user_id'):
        headers['X-User-Id'] = str(request.user_id)
    
    if request.method == 'GET':
        response = forward_request('tasks', 'tasks', 'GET', None, headers, request.args)
        return make_response(response[0], response[1], response[2].items())
    elif request.method == 'POST':
        response = forward_request('tasks', 'tasks', 'POST', request.get_json(), headers)
        return make_response(response[0], response[1], response[2].items())

@app.route('/api/tasks/<int:task_id>', methods=['GET', 'PUT', 'DELETE'])
def task(task_id):
    headers = dict(request.headers)
    if hasattr(request, 'user_id'):
        headers['X-User-Id'] = str(request.user_id)
    
    if request.method == 'GET':
        response = forward_request('tasks', f'tasks/{task_id}', 'GET', None, headers)
    elif request.method == 'PUT':
        response = forward_request('tasks', f'tasks/{task_id}', 'PUT', request.get_json(), headers)
    elif request.method == 'DELETE':
        response = forward_request('tasks', f'tasks/{task_id}', 'DELETE', None, headers)
    
    return make_response(response[0], response[1], response[2].items())

# Notifications routes
@app.route('/api/notifications', methods=['GET'])
def notifications():
    headers = dict(request.headers)
    if hasattr(request, 'user_id'):
        headers['X-User-Id'] = str(request.user_id)
    
    response = forward_request('notifications', 'notifications', 'GET', None, headers, request.args)
    return make_response(response[0], response[1], response[2].items())

@app.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
def mark_notification_read(notification_id):
    headers = dict(request.headers)
    if hasattr(request, 'user_id'):
        headers['X-User-Id'] = str(request.user_id)
    
    response = forward_request('notifications', f'notifications/{notification_id}/read', 'PUT', None, headers)
    return make_response(response[0], response[1], response[2].items())

@app.route('/')
def serve():
    return send_from_directory('static', 'index.html')

if __name__ == '__main__':
    # Disable reloader and use single thread for Python 3.13 compatibility
    app.run(debug=False, port=5000, use_reloader=False, threaded=False)
