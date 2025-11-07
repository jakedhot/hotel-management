from app import create_app, db
from app.models import User, Room, Service


app = create_app()
from app import create_app, db
import os

app = create_app()

def setup_database():
    with app.app_context():
        db.create_all()
        print("✅ Database ready")

def create_upload_dirs():
    """Create necessary directories for file uploads"""
    upload_dirs = [
        os.path.join('app', 'static', 'uploads', 'rooms'),
        os.path.join('app', 'static', 'images')
    ]
    
    for dir_path in upload_dirs:
        os.makedirs(dir_path, exist_ok=True)
    print("✅ Upload directories created")

if __name__ == '__main__':
    setup_database()
    create_upload_dirs()
    
    print("🚀 Hotel Management System Started!")
    print("📍 Local: http://localhost:5000")
    print("🌍 Public: Use 'ssh -R 80:localhost:5000 serveo.net' to get public URL")
    print("⏹️  Press Ctrl+C to stop the server")
    
    app.run(host='0.0.0.0', port=5000, debug=False)

# Create upload directories
with app.app_context():
    upload_dirs = [
        os.path.join(app.root_path, 'static', 'uploads', 'rooms'),
        os.path.join(app.root_path, 'static', 'images')
    ]
    
    for dir_path in upload_dirs:
        os.makedirs(dir_path, exist_ok=True)

# Using application context to create tables and initial data
with app.app_context():
    try:
        db.create_all()
        
        # Create default admin user if not exists
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@hotel.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Create some sample rooms
            sample_rooms = [
                Room(room_number='101', room_type='single', price_per_night=100, capacity=1, description='Cozy single room', amenities='WiFi, TV, AC'),
                Room(room_number='102', room_type='double', price_per_night=150, capacity=2, description='Comfortable double room', amenities='WiFi, TV, AC, Mini-bar'),
                Room(room_number='201', room_type='suite', price_per_night=250, capacity=3, description='Luxurious suite', amenities='WiFi, TV, AC, Mini-bar, Jacuzzi'),
                Room(room_number='202', room_type='single', price_per_night=120, capacity=1, description='Deluxe single room', amenities='WiFi, TV, AC, Coffee maker'),
                Room(room_number='103', room_type='double', price_per_night=180, capacity=2, description='Executive double room', amenities='WiFi, TV, AC, Mini-bar, Balcony'),
            ]
            
            for room in sample_rooms:
                if not Room.query.filter_by(room_number=room.room_number).first():
                    db.session.add(room)
            
            # Create sample services
            sample_services = [
                Service(name='Breakfast', description='Continental breakfast buffet', price=15),
                Service(name='Laundry', description='Laundry and dry cleaning service', price=25),
                Service(name='Airport Transfer', description='Airport pickup and drop-off', price=50),
                Service(name='Spa', description='Wellness and spa treatment', price=80),
                Service(name='Room Service', description='24/7 room service', price=10),
            ]
            
            for service in sample_services:
                if not Service.query.filter_by(name=service.name).first():
                    db.session.add(service)
            
            # Create sample employee
            if not User.query.filter_by(username='employee').first():
                employee = User(
                    username='employee',
                    email='employee@hotel.com',
                    role='employee'
                )
                employee.set_password('employee123')
                db.session.add(employee)
            
            # Create sample customer
            if not User.query.filter_by(username='customer').first():
                customer = User(
                    username='customer',
                    email='customer@example.com',
                    role='customer'
                )
                customer.set_password('customer123')
                db.session.add(customer)
            
            db.session.commit()
            print("✅ Database initialized with sample data")
            print("🔑 Default logins:")
            print("   Admin: admin / admin123")
            print("   Employee: employee / employee123")
            print("   Customer: customer / customer123")
            
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        db.session.rollback()

if __name__ == '__main__':
    try:
        print("🚀 Starting Hotel Management System...")
        print("🌐 Application will be available at: http://localhost:8000")
        print("⏹️  Press Ctrl+C to stop the server")
        app.run(host='0.0.0.0', port=8000, debug=False)  # Make sure it's '0.0.0.0' not '127.0.0.1'
    except Exception as e:
        print(f"❌ Error starting server: {e}")