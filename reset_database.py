import os
from app import create_app, db
from app.models import User, Room, Service

def reset_database():
    app = create_app()
    
    with app.app_context():
        # Delete existing database
        db_path = 'hotel.db'
        if os.path.exists(db_path):
            os.remove(db_path)
            print("🗑️  Old database deleted")
        
        # Create new tables
        db.create_all()
        print("✅ New database created with updated schema")
        
        # Add sample data
        add_sample_data()
        
def add_sample_data():
    # Create default admin user
    admin = User(
        username='admin',
        email='admin@hotel.com',
        role='admin'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create sample employee
    employee = User(
        username='employee',
        email='employee@hotel.com',
        role='employee'
    )
    employee.set_password('employee123')
    db.session.add(employee)
    
    # Create sample customer
    customer = User(
        username='customer',
        email='customer@example.com',
        role='customer'
    )
    customer.set_password('customer123')
    db.session.add(customer)
    
    # Create sample rooms with beach-themed descriptions
    sample_rooms = [
        Room(
            room_number='101',
            room_type='beach_view',
            price_per_night=150,
            capacity=2,
            description='Beautiful room with stunning beach views. Wake up to the sound of waves.',
            amenities='WiFi, Ocean View, AC, King Bed, Balcony',
            photo_url='/static/images/beach-view-1.jpg'
        ),
        Room(
            room_number='102',
            room_type='ocean_front',
            price_per_night=250,
            capacity=3,
            description='Luxurious ocean front suite with private balcony and panoramic sea views.',
            amenities='WiFi, Ocean Front, AC, King Bed, Balcony, Mini-bar, Jacuzzi',
            photo_url='/static/images/ocean-front-1.jpg'
        ),
        Room(
            room_number='201',
            room_type='suite',
            price_per_night=200,
            capacity=4,
            description='Spacious family suite perfect for beach vacations with kids.',
            amenities='WiFi, Partial Ocean View, AC, Two Queen Beds, Sofa Bed',
            photo_url='/static/images/suite-1.jpg'
        ),
        Room(
            room_number='202',
            room_type='deluxe',
            price_per_night=180,
            capacity=2,
            description='Deluxe room with modern amenities and beautiful garden views.',
            amenities='WiFi, Garden View, AC, Queen Bed, Coffee Maker',
            photo_url='/static/images/deluxe-1.jpg'
        )
    ]
    
    for room in sample_rooms:
        db.session.add(room)
    
    # Create sample services
    sample_services = [
        Service(name='Beach Breakfast', description='Continental breakfast served with ocean view', price=25),
        Service(name='Spa Treatment', description='Relaxing beachside spa and massage', price=80),
        Service(name='Snorkeling Tour', description='Guided snorkeling adventure', price=45),
        Service(name='Beach Dinner', description='Romantic dinner on the beach', price=120),
        Service(name='Water Sports', description='Jet ski and paddle board rental', price=60),
    ]
    
    for service in sample_services:
        db.session.add(service)
    
    db.session.commit()
    print("✅ Sample data added successfully")
    print("🔑 Default logins:")
    print("   Admin: admin / admin123")
    print("   Employee: employee / employee123")
    print("   Customer: customer / customer123")

if __name__ == '__main__':
    reset_database()