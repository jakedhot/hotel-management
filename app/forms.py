from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, DateField, IntegerField, TextAreaField, SelectField, FloatField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered.')

class ReservationForm(FlaskForm):
    check_in = DateField('Check-in Date', validators=[DataRequired()])
    check_out = DateField('Check-out Date', validators=[DataRequired()])
    guests = IntegerField('Number of Guests', validators=[DataRequired()])
    special_requests = TextAreaField('Special Requests')
    submit = SubmitField('Book Now')

from flask_wtf.file import FileField, FileAllowed
from werkzeug.utils import secure_filename
import os

class RoomForm(FlaskForm):
    room_number = StringField('Room Number', validators=[DataRequired()])
    room_type = SelectField('Room Type', choices=[
        ('single', 'Single'),
        ('double', 'Double'),
        ('suite', 'Suite'),
        ('deluxe', 'Deluxe'),
        ('beach_view', 'Beach View'),
        ('ocean_front', 'Ocean Front')
    ], validators=[DataRequired()])
    price_per_night = FloatField('Price per Night', validators=[DataRequired()])
    capacity = IntegerField('Capacity', validators=[DataRequired()])
    description = TextAreaField('Description')
    amenities = TextAreaField('Amenities')
    photo = FileField('Room Photo', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])  # No DataRequired() - makes it optional
    submit = SubmitField('Add Room')