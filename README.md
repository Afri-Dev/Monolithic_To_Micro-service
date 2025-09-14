# Task Manager Applications

This repository contains two versions of a Task Manager application:
1. Monolithic application (in `/monolithic_app`)
2. Microservices-based application (in `/microservices`)

## 🏗️ Monolithic Application

A single, self-contained Flask application with all functionality in one codebase.

### 🚀 Quick Start

```bash
# 1. Navigate to the monolithic app directory
cd monolithic_app

# 2. Create and activate a virtual environment (recommended)
python -m venv venv
.\venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize the database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# 5. Run the application
python run.py  # or `python app.py`

# 6. Open in browser
start http://localhost:5000  # On Windows
# open http://localhost:5000  # On macOS
# xdg-open http://localhost:5000  # On Linux
```

### 🔍 API Endpoints
- `GET /api/tasks` - List all tasks
- `POST /api/tasks` - Create a new task
- `GET /api/tasks/<id>` - Get a specific task
- `PUT /api/tasks/<id>` - Update a task
- `DELETE /api/tasks/<id>` - Delete a task

### 📁 Project Structure
```
monolithic_app/
├── static/           # Frontend files (HTML, CSS, JS)
├── instance/         # Database and instance files
├── app.py            # Main application file
├── run.py            # Application runner
└── requirements.txt  # Python dependencies
```

## 🏗️ Microservices Application

A distributed application with independent services:

### 🚀 Quick Start

#### 1. Start All Services

```bash
# In separate terminal windows:

# API Gateway (port 5000)
cd microservices/gateway
pip install -r requirements.txt
python app.py

# Tasks Service (port 5001)
cd ../tasks
pip install -r requirements.txt
python app.py

# Users Service (port 5002)
cd ../users
pip install -r requirements.txt
python app.py

# Notifications Service (port 5003)
cd ../notifications
pip install -r requirements.txt
python app.py
```

### 🔍 Services Overview

| Service | Port | Description |
|---------|------|-------------|
| API Gateway | 5000 | Routes requests to appropriate services |
| Tasks | 5001 | Manages tasks |
| Users | 5002 | Handles authentication and user profiles |
| Notifications | 5003 | Sends notifications |

### 📁 Project Structure
```
microservices/
├── gateway/          # API Gateway
├── tasks/            # Tasks service
├── users/            # Users service
└── notifications/    # Notifications service
```
- Separate databases for each service

### Setup

1. Install dependencies for each service:
   ```
   cd microservices/gateway && pip install -r requirements.txt && cd ..
   cd tasks && pip install -r requirements.txt && cd ..
   cd users && pip install -r requirements.txt && cd ..
   cd notifications && pip install -r requirements.txt && cd ..
   ```

2. Run each service in a separate terminal:
   ```
   # Terminal 1 - API Gateway
   cd microservices/gateway
   python app.py
   
   # Terminal 2 - Tasks Service
   cd microservices/tasks
   python app.py
   
   # Terminal 3 - Users Service
   cd microservices/users
   python app.py
   
   # Terminal 4 - Notifications Service
   cd microservices/notifications
   python app.py
   ```

3. Open your browser and navigate to:
   ```
   http://localhost:5000/static/index.html
   ```

## Comparing the Architectures

### Monolithic
- **Pros**:
  - Simpler to develop and test
  - Easier deployment
  - Simpler debugging
  
- **Cons**:
  - Tightly coupled components
  - Harder to scale individual components
  - Single point of failure

### Microservices
- **Pros**:
  - Independent scaling of services
  - Technology flexibility
  - Better fault isolation
  - Easier to maintain and update individual services
  
- **Cons**:
  - More complex architecture
  - Network latency between services
  - More challenging to test and debug
  - Requires more infrastructure

## API Documentation

### Monolithic API (port 5000)
- `GET /api/tasks` - Get all tasks
- `POST /api/tasks` - Create a new task
- `GET /api/tasks/<id>` - Get a specific task
- `PUT /api/tasks/<id>` - Update a task
- `DELETE /api/tasks/<id>` - Delete a task

### Microservices API (via Gateway on port 5000)
- `POST /api/register` - Register a new user
- `POST /api/login` - Login and get JWT token
- `GET /api/tasks` - Get all tasks (requires auth)
- `POST /api/tasks` - Create a new task (requires auth)
- `GET /api/notifications` - Get user notifications (requires auth)

## Development

### Database
Both applications use SQLite for simplicity. In a production environment, you might want to use a more robust database like PostgreSQL.

### Environment Variables
For production, you should set the following environment variables:
- `SECRET_KEY` - For JWT token signing
- Database connection strings
- Service URLs (for microservices)

## License

MIT
