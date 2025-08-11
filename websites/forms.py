from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField,FloatField,PasswordField, BooleanField, SubmitField, EmailField, SelectField
from wtforms.validators import DataRequired, length, NumberRange, EqualTo
from flask_wtf.file import FileRequired, FileField

class SignupForm(FlaskForm):
    email= EmailField('Email', validators=[DataRequired()])
    username= StringField('Username', validators=[DataRequired(), length(min=2)])
    password= PasswordField('Password', validators=[DataRequired(), length(min=6)])
    confirm_password= PasswordField('Confirm_password', validators=[DataRequired(),length(min=6), EqualTo('password', message='Passwords must be match')])
    submit= SubmitField('Sign Up')

class LoginForm(FlaskForm):
    email= EmailField('Email', validators=[DataRequired()])
    password= PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log in')

# This is for forgot password::
class ResetRequestForm(FlaskForm):
    email= EmailField('Email', validators=[DataRequired()])
    submit = SubmitField('Reset Password')

class Changed_Requested_PasswordForm(FlaskForm):
    password= PasswordField('Password', validators=[DataRequired(), length(min=6)])
    confirm_password= PasswordField('Confirm_password', validators=[DataRequired(),length(min=6), EqualTo('password', message='Passwords must be match')])
    submit= SubmitField('Changed Password')

# Create a form for changing Password:
class ChangedPasswordForm(FlaskForm):
    current_password= PasswordField('Current Password', validators=[DataRequired(), length(min=6)])
    new_password= PasswordField('New Password', validators=[DataRequired(), length(min=6)])
    confirm_new_password= PasswordField('Confirm New Password', validators=[DataRequired(), length(min=6)])
    changed_password= SubmitField('Changed Password')

# Create a form for shopping items::
class ShoppingItemsForm(FlaskForm):
    product_name= StringField('Name of the the Product', validators=[DataRequired()])
    current_price= FloatField('Current Price', validators=[DataRequired()])
    previous_price= FloatField('Previous Price', validators=[DataRequired()])
    in_stock= IntegerField('In Stock', validators=[DataRequired(), NumberRange(min=0)])
    product_picture= FileField('Product Picture', validators=[DataRequired()])
    flash_sale=BooleanField('Flash Sale')

    add_product= SubmitField('Add Product')
    update_product= SubmitField('Update')

# Create a form for see updated order status:
class OrderForm(FlaskForm):
    order_status = SelectField('Order Status', choices=[('Pending', 'Pending'),
                                                    ('Accepted', 'Accepted'),
                                                    ('Out for Delivery', 'Out for Delivery'),
                                                    ('Delivered', 'Delivered'),
                                                    ('Canceled', 'Canceled')])
    
    update = SubmitField('Update Status')