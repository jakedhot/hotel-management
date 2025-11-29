from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, date
import os
from werkzeug.utils import secure_filename
from app.models import db, User, Room, Reservation, Guest, Service, ServiceRequest
from app.forms import ReservationForm, RoomForm

main_bp = Blueprint('main', __name__)

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                flash('Access denied.', 'danger')
                return redirect(url_for('main.dashboard'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def save_room_photo(photo_file):
    if photo_file and photo_file.filename:
        filename = secure_filename(photo_file.filename)
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.join('app', 'static', 'uploads', 'rooms')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        
        filepath = os.path.join(upload_dir, filename)
        photo_file.save(filepath)
        
        return f"/static/uploads/rooms/{filename}"
    return None

# Public routes
@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/rooms')
def rooms():
    available_rooms = Room.query.filter_by(is_available=True).all()
    return render_template('rooms.html', rooms=available_rooms)

@main_bp.route('/book/<int:room_id>', methods=['GET', 'POST'])
@login_required
def book_room(room_id):
    room = Room.query.get_or_404(room_id)
    form = ReservationForm()
    
    if form.validate_on_submit():
        # Calculate total price
        nights = (form.check_out.data - form.check_in.data).days
        total_price = nights * room.price_per_night
        
        reservation = Reservation(
            user_id=current_user.id,
            room_id=room.id,
            check_in=form.check_in.data,
            check_out=form.check_out.data,
            total_price=total_price,
            special_requests=form.special_requests.data
        )
        
        db.session.add(reservation)
        db.session.commit()
        
        flash('Room booked successfully!', 'success')
        return redirect(url_for('main.customer_dashboard'))
    
    return render_template('book_room.html', room=room, form=form)

# Dashboard routes
@main_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('main.admin_dashboard'))
    elif current_user.role == 'employee':
        return redirect(url_for('main.employee_dashboard'))
    else:
        return redirect(url_for('main.customer_dashboard'))

@main_bp.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    # Admin statistics
    total_rooms = Room.query.count()
    available_rooms = Room.query.filter_by(is_available=True).count()
    total_reservations = Reservation.query.count()
    active_reservations = Reservation.query.filter(
        Reservation.status.in_(['confirmed', 'checked_in'])
    ).count()
    
    return render_template('admin/dashboard.html',
                         total_rooms=total_rooms,
                         available_rooms=available_rooms,
                         total_reservations=total_reservations,
                         active_reservations=active_reservations)

@main_bp.route('/customer/dashboard')
@login_required
def customer_dashboard():
    user_reservations = Reservation.query.filter_by(user_id=current_user.id).order_by(Reservation.created_at.desc()).all()
    return render_template('customer/dashboard.html', reservations=user_reservations)

@main_bp.route('/employee/dashboard')
@login_required
@role_required('employee')
def employee_dashboard():
    today_reservations = Reservation.query.filter(
        Reservation.check_in <= date.today(),
        Reservation.check_out >= date.today(),
        Reservation.status.in_(['confirmed', 'checked_in'])
    ).all()
    return render_template('employee/dashboard.html', reservations=today_reservations)

# Admin room management routes
@main_bp.route('/admin/rooms')
@login_required
@role_required('admin')
def admin_rooms():
    rooms = Room.query.all()
    form = RoomForm()
    return render_template('admin/rooms.html', rooms=rooms, form=form)

@main_bp.route('/admin/rooms/add', methods=['POST'])
@login_required
@role_required('admin')
def admin_add_room():
    form = RoomForm()
    if form.validate_on_submit():
        photo_url = save_room_photo(form.photo.data)
        
        room = Room(
            room_number=form.room_number.data,
            room_type=form.room_type.data,
            price_per_night=form.price_per_night.data,
            capacity=form.capacity.data,
            description=form.description.data,
            amenities=form.amenities.data,
            photo_url=photo_url
        )
        db.session.add(room)
        db.session.commit()
        flash('Room added successfully!', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'Error in {getattr(form, field).label.text}: {error}', 'danger')
    
    return redirect(url_for('main.admin_rooms'))

@main_bp.route('/admin/rooms/edit/<int:room_id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_edit_room(room_id):
    room = Room.query.get_or_404(room_id)
    form = RoomForm()
    
    if form.validate_on_submit():
        # Handle photo upload
        if form.photo.data:
            photo_url = save_room_photo(form.photo.data)
            if photo_url:
                room.photo_url = photo_url
        
        # Update room details
        room.room_number = form.room_number.data
        room.room_type = form.room_type.data
        room.price_per_night = form.price_per_night.data
        room.capacity = form.capacity.data
        room.description = form.description.data
        room.amenities = form.amenities.data
        
        db.session.commit()
        flash('Room updated successfully!', 'success')
        return redirect(url_for('main.admin_rooms'))
    
    # Pre-populate form with existing data
    elif request.method == 'GET':
        form.room_number.data = room.room_number
        form.room_type.data = room.room_type
        form.price_per_night.data = room.price_per_night
        form.capacity.data = room.capacity
        form.description.data = room.description
        form.amenities.data = room.amenities
    
    return render_template('admin/edit_room.html', form=form, room=room)

@main_bp.route('/admin/rooms/delete/<int:room_id>')
@login_required
@role_required('admin')
def admin_delete_room(room_id):
    room = Room.query.get_or_404(room_id)
    db.session.delete(room)
    db.session.commit()
    flash('Room deleted successfully!', 'success')
    return redirect(url_for('main.admin_rooms'))

@main_bp.route('/admin/rooms/toggle/<int:room_id>')
@login_required
@role_required('admin')
def admin_toggle_room(room_id):
    room = Room.query.get_or_404(room_id)
    room.is_available = not room.is_available
    db.session.commit()
    
    status = "available" if room.is_available else "occupied"
    flash(f'Room marked as {status}!', 'success')
    return redirect(url_for('main.admin_rooms'))

# Admin reservations routes
@main_bp.route('/admin/reservations')
@login_required
@role_required('admin')
def admin_reservations():
    # Get all reservations with user and room information
    reservations = Reservation.query.join(User).join(Room).order_by(Reservation.created_at.desc()).all()
    
    # Statistics
    total_reservations = len(reservations)
    confirmed_reservations = len([r for r in reservations if r.status == 'confirmed'])
    checked_in_reservations = len([r for r in reservations if r.status == 'checked_in'])
    checked_out_reservations = len([r for r in reservations if r.status == 'checked_out'])
    
    return render_template('admin/reservations.html',
                         reservations=reservations,
                         total_reservations=total_reservations,
                         confirmed_reservations=confirmed_reservations,
                         checked_in_reservations=checked_in_reservations,
                         checked_out_reservations=checked_out_reservations)

@main_bp.route('/admin/reservations/update_status/<int:reservation_id>/<status>')
@login_required
@role_required('admin')
def admin_update_reservation_status(reservation_id, status):
    reservation = Reservation.query.get_or_404(reservation_id)
    valid_statuses = ['confirmed', 'checked_in', 'checked_out', 'cancelled']
    
    if status in valid_statuses:
        reservation.status = status
        db.session.commit()
        flash(f'Reservation #{reservation_id} status updated to {status}', 'success')
    else:
        flash('Invalid status', 'danger')
    
    return redirect(url_for('main.admin_reservations'))

# Employee functionality routes
@main_bp.route('/employee/reservations')
@login_required
@role_required('employee')
def employee_reservations():
    reservations = Reservation.query.filter(
        Reservation.status.in_(['confirmed', 'checked_in'])
    ).order_by(Reservation.check_in).all()
    return render_template('employee/reservations.html', reservations=reservations)

@main_bp.route('/employee/check_in/<int:reservation_id>')
@login_required
@role_required('employee')
def employee_check_in(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    reservation.status = 'checked_in'
    db.session.commit()
    flash(f'Checked in reservation #{reservation_id}', 'success')
    return redirect(url_for('main.employee_reservations'))

@main_bp.route('/employee/check_out/<int:reservation_id>')
@login_required
@role_required('employee')
def employee_check_out(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    reservation.status = 'checked_out'
    db.session.commit()
    flash(f'Checked out reservation #{reservation_id}', 'success')
    return redirect(url_for('main.employee_reservations'))

# Admin user management routes
@main_bp.route('/admin/users')
@login_required
@role_required('admin')
def admin_users():
    # Get all users with their reservations count
    users = User.query.all()
    
    # Statistics
    total_users = len(users)
    admin_count = len([u for u in users if u.role == 'admin'])
    employee_count = len([u for u in users if u.role == 'employee'])
    customer_count = len([u for u in users if u.role == 'customer'])
    
    return render_template('admin/users.html',
                         users=users,
                         total_users=total_users,
                         admin_count=admin_count,
                         employee_count=employee_count,
                         customer_count=customer_count)

@main_bp.route('/admin/users/add', methods=['POST'])
@login_required
@role_required('admin')
def admin_add_user():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role')
    
    # Check if user already exists
    if User.query.filter_by(username=username).first():
        flash('Username already exists!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    if User.query.filter_by(email=email).first():
        flash('Email already registered!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    # Create new user
    new_user = User(
        username=username,
        email=email,
        role=role
    )
    new_user.set_password(password)
    
    db.session.add(new_user)
    db.session.commit()
    
    flash(f'User {username} created successfully as {role}!', 'success')
    return redirect(url_for('main.admin_users'))

@main_bp.route('/admin/users/update/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def admin_update_user(user_id):
    user = User.query.get_or_404(user_id)
    
    username = request.form.get('username')
    email = request.form.get('email')
    role = request.form.get('role')
    
    # Check if username is taken by another user
    existing_user = User.query.filter_by(username=username).first()
    if existing_user and existing_user.id != user_id:
        flash('Username already taken!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    # Check if email is taken by another user
    existing_email = User.query.filter_by(email=email).first()
    if existing_email and existing_email.id != user_id:
        flash('Email already registered!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    # Update user
    user.username = username
    user.email = email
    user.role = role
    
    db.session.commit()
    flash('User updated successfully!', 'success')
    return redirect(url_for('main.admin_users'))

@main_bp.route('/admin/users/change_role/<int:user_id>/<role>')
@login_required
@role_required('admin')
def admin_change_role(user_id, role):
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot change your own role!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    valid_roles = ['admin', 'employee', 'customer']
    if role in valid_roles:
        user.role = role
        db.session.commit()
        flash(f'User role changed to {role}!', 'success')
    else:
        flash('Invalid role!', 'danger')
    
    return redirect(url_for('main.admin_users'))

@main_bp.route('/admin/users/delete/<int:user_id>')
@login_required
@role_required('admin')
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot delete yourself!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    # Check if user has reservations
    if user.reservations:
        flash('Cannot delete user with existing reservations!', 'danger')
        return redirect(url_for('main.admin_users'))
    
    db.session.delete(user)
    db.session.commit()
    
    flash('User deleted successfully!', 'success')
    return redirect(url_for('main.admin_users'))

# API endpoints
@main_bp.route('/api/check_availability')
def check_availability():
    check_in = request.args.get('check_in')
    check_out = request.args.get('check_out')
    guests = request.args.get('guests', 1, type=int)
    
    if not check_in or not check_out:
        return jsonify({'error': 'Missing check_in or check_out parameters'}), 400
    
    try:
        # Convert string dates to date objects
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        # Find conflicting reservations
        conflicting_reservations = Reservation.query.filter(
            Reservation.status.in_(['confirmed', 'checked_in']),
            Reservation.check_in < check_out_date,
            Reservation.check_out > check_in_date
        ).all()
        
        conflicting_room_ids = [r.room_id for r in conflicting_reservations]
        
        # Find available rooms
        query = Room.query.filter(
            Room.is_available == True,
            Room.capacity >= guests
        )
        
        if conflicting_room_ids:
            query = query.filter(Room.id.notin_(conflicting_room_ids))
            
        available_rooms = query.all()
        
        rooms_data = [{
            'id': room.id,
            'room_number': room.room_number,
            'room_type': room.room_type,
            'price_per_night': room.price_per_night,
            'capacity': room.capacity
        } for room in available_rooms]
        
        return jsonify(rooms_data)
    
    except ValueError as e:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
@main_bp.route('/test-users')
def test_users():
    return "Users route is working! If you can see this, the route exists.";