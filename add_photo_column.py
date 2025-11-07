from app import create_app, db
from app.models import Room

def add_photo_column():
    app = create_app()
    
    with app.app_context():
        # Manually add the column using SQLAlchemy
        from sqlalchemy import text
        
        try:
            # Check if column exists
            result = db.session.execute(text("PRAGMA table_info(room)"))
            columns = [row[1] for row in result]
            
            if 'photo_url' not in columns:
                # Add the column
                db.session.execute(text("ALTER TABLE room ADD COLUMN photo_url VARCHAR(255)"))
                db.session.commit()
                print("✅ Added photo_url column to room table")
            else:
                print("✅ photo_url column already exists")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            db.session.rollback()

if __name__ == '__main__':
    add_photo_column()