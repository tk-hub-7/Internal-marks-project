from pymongo import MongoClient, ReadPreference
from datetime import datetime
from bson import ObjectId
import os

# MongoDB connection
client = None
db = None

def init_db(app):
    """Initialize MongoDB connection"""
    global client, db
    
    try:
        mongo_uri = app.config['MONGO_URI']
        
        # Configure MongoDB client with replica set support
        client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=30000,  # 30 seconds timeout
            connectTimeoutMS=30000,
            socketTimeoutMS=30000,
            retryWrites=True,
            retryReads=True,
            # Allow reading from secondary nodes in replica set
            readPreference='secondaryPreferred',
            maxPoolSize=50,
            minPoolSize=10
        )
        
        # Test connection
        client.admin.command('ping')
        print("[OK] MongoDB connection successful!")
        
        # Get database with secondary read preference
        db = client.get_database('student_management')
        print("[OK] Database 'student_management' connected")
        
        # Create indexes for better performance
        db.faculty.create_index('email', unique=True)
        db.students.create_index('roll_number', unique=True)
        db.subjects.create_index('subject_code', unique=True)
        print("[OK] Database indexes created")
        
        return db
    except Exception as e:
        print(f"[X] MongoDB connection failed: {str(e)}")
        raise

def get_db():
    """Get database instance"""
    return db

# Helper functions for MongoDB operations
def to_dict(doc):
    """Convert MongoDB document to dict with _id as string"""
    if doc:
        doc['_id'] = str(doc['_id'])
        return doc
    return None

def to_object_id(id_str):
    """Convert string ID to ObjectId"""
    try:
        return ObjectId(id_str)
    except:
        return None
