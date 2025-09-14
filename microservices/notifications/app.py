from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///notifications.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy()
db.init_app(app)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'message': self.message,
            'created_at': self.created_at.isoformat(),
            'read': self.read
        }

with app.app_context():
    db.create_all()

# Routes
@app.route('/notifications', methods=['GET'])
def get_notifications():
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    notifications = Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).all()
    return jsonify([n.to_dict() for n in notifications])

@app.route('/notifications', methods=['POST'])
def create_notification():
    data = request.get_json()
    
    notification = Notification(
        user_id=data['user_id'],
        message=data['message']
    )
    
    db.session.add(notification)
    db.session.commit()
    
    # In a real app, you might want to send an email or push notification here
    print(f"New notification for user {data['user_id']}: {data['message']}")
    
    return jsonify(notification.to_dict()), 201

@app.route('/notifications/<int:notification_id>/read', methods=['PUT'])
def mark_as_read(notification_id):
    user_id = request.headers.get('X-User-Id', type=int)
    if not user_id:
        return jsonify({'error': 'User ID is required'}), 400
        
    notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first_or_404()
    notification.read = True
    db.session.commit()
    
    return jsonify(notification.to_dict())

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5003)
