from .import db
from flask import current_app
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
# from itsdangerous import TimedJSONWebSignatureSerializer as Serializer ::-->> This is the oldest version
from itsdangerous import URLSafeTimedSerializer



class Customer(db.Model, UserMixin):
    id= db.Column(db.Integer, primary_key= True)
    email= db.Column(db.String(50), nullable=False)
    username= db.Column(db.String(80), nullable= False)
    password_hash= db.Column(db.String(128), unique=True, nullable=False)
    date_joind= db.Column(db.DateTime, default=datetime.utcnow)

    # Stablishing the relationship between ,
    # 1.Customer with Cart & Order::
    cart_items= db.relationship('Cart', backref=db.backref('customer', lazy=True))
    orders = db.relationship('Order', backref=db.backref('customer', lazy=True))

    # Here we have to used distructor for accesing and defining the password::
    @property
    def password(self):
        raise AttributeError('Password is not a readable Attribute!')


    @password.setter
    def password(self, password):
        # self.password_hash(self.password_hash(password=password))
        self.password_hash= generate_password_hash(password)


    def verify_password(self, password):
        return check_password_hash(self.password_hash, password=password)

    # Now for reset_password:: Create itsdanger Token ::
    def get_token(self):
        serial = URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='password_reset')
        return serial.dumps({'customer_id':self.id}).encode('utf-8')

    # Now verify this created Token:
    @staticmethod
    def verify_token(token, max_age=300):
        serial = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        try:
            customer_id= serial.loads(token, max_age=max_age)['customer_id']
        except Exception:
            return None
        return Customer.query.get(customer_id)

    def __str__(self):
        return '<Customer %r>' % Customer.id


class Product(db.Model):
    id= db.Column(db.Integer, primary_key=True)
    product_name= db.Column(db.String(80), nullable=True)
    current_price= db.Column(db.String(80), nullable=True)
    previous_price= db.Column(db.String(80), nullable=True)
    in_stock= db.Column(db.Integer, nullable=True, default=0)
    product_picture= db.Column(db.String(80), nullable=True)
    flash_sale= db.Column(db.String(80), nullable=True)
    date_added= db.Column(db.DateTime, default=datetime.utcnow)

    # Stablishing the relationship between ,
    # 2.Product with Cart & Order::
    carts= db.relationship('Cart', backref=db.backref('product', lazy=True))
    orders= db.relationship('Order', backref=db.backref('order', lazy=True))


    def __str__(self):
        return '<Product %r>' % self.product_name
    

class Cart(db.Model):
    id= db.Column(db.Integer, primary_key=True)
    quantity= db.Column(db.Integer, nullable=False)

    customer_link = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    product_link= db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)

    # Customer, Product ::


    def __str__(self):
        return '<Cart %r>' % self.id


class Order(db.Model):
    id= db.Column(db.Integer, primary_key=True)
    quantity= db.Column(db.Integer, nullable=False)
    price= db.Column(db.Float, nullable=False)
    status= db.Column(db.String(100), nullable=False)
    payment_id= db.Column(db.String(1000), nullable=False)

    customer_link = db.Column(db.Integer, db.ForeignKey('customer.id'), nullable=False)
    product_link = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)

    product = db.relationship('Product', back_populates="orders")

    def __str__(self):
        return '<Order %r>' % self.id

