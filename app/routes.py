from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from functools import wraps
from datetime import datetime, date
import os
from werkzeug.utils import secure_filename
from app.models import db, Room, Reservation, Guest, Service, ServiceRequest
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

@main_bp.route('/admin/rooms/add', methods=['POST'])  # Changed endpoint
@login_required
@role_required('admin')
def admin_add_room():  # Changed function name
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