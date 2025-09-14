from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy()
db.init_app(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'completed': self.completed
        }

with app.app_context():
    db.create_all()

# Routes
@app.route('/tasks', methods=['GET'])
def get_tasks():
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    tasks = Task.query.filter_by(user_id=user_id).all()
    return jsonify([task.to_dict() for task in tasks])

@app.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    task = db.session.get(Task, task_id)
    if not task or task.user_id != user_id:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task.to_dict())

@app.route('/tasks', methods=['POST'])
def create_task():
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    data = request.get_json()
    task = Task(
        user_id=user_id,
        title=data['title'],
        description=data.get('description', '')
    )
    db.session.add(task)
    db.session.commit()
    
    # Notify the notifications service
    try:
        import requests
        requests.post(
            'http://localhost:5003/notifications',
            json={
                'user_id': user_id,
                'message': f'Task created: {data["title"]}'
            }
        )
    except:
        pass  # In a real app, you'd want to handle this more gracefully
    
    return jsonify(task.to_dict()), 201

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()
    data = request.get_json()
    
    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'completed' in data:
        task.completed = data['completed']
    
    db.session.commit()
    return jsonify(task.to_dict())

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    return '', 204

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # Disable reloader and debug mode for Python 3.13 compatibility
    app.run(debug=False, port=5001, use_reloader=False, threaded=False)
