# This is my user Interection page where i have to defines how a user can intrect with this websites::

from flask import Blueprint, render_template, redirect, flash, session,url_for
from .forms import LoginForm, SignupForm, ChangedPasswordForm, ResetRequestForm, Changed_Requested_PasswordForm
from .models import Customer
from flask_mail import Message 
from . import db, mail
from flask_login import login_user, login_required, logout_user
# from werkzeug.security import generate_password_hash

auth = Blueprint('auth', __name__)

@auth.route('/signup', methods=['POST', 'GET'])
def signup():
    form= SignupForm()
    if form.validate_on_submit():
        email= form.email.data
        username= form.username.data
        password= form.password.data
        confirm_password= form.confirm_password.data

        if password == confirm_password:
            new_customer= Customer()
            new_customer.email= email
            new_customer.username= username
            new_customer.password= confirm_password

            try:
                db.session.add(new_customer)
                db.session.commit()
                flash("Account created successfully!")
                return redirect('/login')
            except Exception as e:
                print(e)
                flash("Account doesn't created! Email already Existed.")
            
            form.email.data=''
            form.username.data=''
            form.password.data=''
            form.confirm_password.data=''

    return render_template('signup.html', form=form)

@auth.route('/login', methods=['POST','GET'])
def login():
    form= LoginForm()
    if form.validate_on_submit():
        email= form.email.data
        password= form.password.data

        # Check these user is already exist or not:
        customer= Customer.query.filter_by(email=email).first()

        if customer:
            if customer.verify_password(password=password):
                login_user(customer)
                return redirect('/')
            else:
                flash("Invalid Email or Password! Please try again.")

        else:
            flash("Account doesn't Exist! Please Sign up.")

    return render_template('login.html', form=form)


@auth.route('/logout', methods=['GET','POST'])
@login_required
def logout():
    logout_user()
    return redirect('/')

# Create a route for Profile::
@auth.route('/profile/<int:customer_id>')
@login_required
def profile(customer_id):
    # return f'customer Id is {customer_id}'
    customer= Customer.query.get(customer_id)
    print('Customer Id', customer_id)
    return render_template('profile.html', customer=customer)


# create a route for changing_password::
@auth.route('/change-password/<int:customer_id>', methods=['POST','GET'])
@login_required
def changed_password(customer_id):
    customer= Customer.query.get(customer_id)
    form= ChangedPasswordForm()
    if form.validate_on_submit():
        current_password= form.current_password.data
        new_password= form.new_password.data
        confirm_new_password= form.confirm_new_password.data

        if customer.verify_password(current_password):
            if new_password == confirm_new_password:
                customer.password = confirm_new_password
                db.session.commit()
                flash('Password has been updated successfully!')
                return redirect(f'/profile/{customer.id}')
            else:
                flash('New password do not match!!')
        else:
            flash('Current Password is Incorrect!')

    return render_template('changed_password.html',form=form)


# -------------------- Create a route for forgot password::----------------------------

def send_mail(customer):
    """
    Generate token and send password reset email to the customer.
    """
    token = customer.get_token()
    msg = Message(
        'Password Reset Request',
        recipients=[customer.email],
        sender='noreply@atiurr.com'
    )
    msg.body = f'''To reset your password, click the following link:
{url_for('auth.reset_token', token=token, _external=True)}

If you did not request this change, simply ignore this email.
'''
    mail.send(msg)  # ✅ Use the mail instance, not the Mail class


# 1. Route for reset_request::
@auth.route('/reset_password', methods= ['POST','GET'])
def reset_request():
    form = ResetRequestForm()

    if form.validate_on_submit:
        customer = Customer.query.filter_by(email=form.email.data).first()
        if customer:
            send_mail(customer)
            flash('Reset request sent. Kindly check your Email')
            return redirect(url_for('auth.login'))
        else:
            flash('No account found with that email.')
    return render_template('reset_request.html', form=form)

@auth.route('/reset_password/<token>', methods= ['POST','GET'])
def reset_token(token):
    customer = Customer.verify_token(token)
    if customer is None:
        flash('This is invalid or expired token. Please try again.')
        return redirect(url_for('auth.reset_request'))


    form = Changed_Requested_PasswordForm()
    if form.validate_on_submit():
        if form.password.data != form.confirm_password.data:
            flash('Password do not match.')
            return render_template('changed_requested_password.html', form=form)
        # hashed_password = generate_password_hash(form.password.data).decode('utf-8')

        # Set new password::
        customer.password = form.password.data
        db.session.commit()
        flash('Password has been changed successfully! Please login.')
        return redirect(url_for('auth.login'))
    return render_template('changed_requested_password.html', form=form)