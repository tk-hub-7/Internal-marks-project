"""
Database migration script to update subjects and students tables
Changes semester/year columns from INTEGER to VARCHAR to support semester codes like 1-1, 1-2
"""

from models import db
from sqlalchemy import text

def migrate_tables():
    """Update subjects and students tables to support semester codes"""
    try:
        # Drop the tables if they exist
        db.session.execute(text('DROP TABLE IF EXISTS marks CASCADE'))
        db.session.execute(text('DROP TABLE IF EXISTS attendance CASCADE'))
        db.session.execute(text('DROP TABLE IF EXISTS biometric_data CASCADE'))
        db.session.execute(text('DROP TABLE IF EXISTS subjects CASCADE'))
        db.session.execute(text('DROP TABLE IF EXISTS students CASCADE'))
        db.session.commit()
        print("✓ Dropped old tables")
        
        # Recreate all tables with new schema
        db.create_all()
        print("✓ Created tables with new schema")
        print("✓ Migration complete! Tables now support semester codes (1-1, 1-2, etc.)")
        
    except Exception as e:
        print(f"✗ Migration failed: {str(e)}")
        db.session.rollback()

if __name__ == '__main__':
    from app import app
    with app.app_context():
        migrate_tables()
