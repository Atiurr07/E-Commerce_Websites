# This is my main Brain page:: where we have to create all my url as well as all directory::
# for user or Customer Purpose::

from flask import Blueprint, redirect,request, render_template, session, flash, jsonify
from flask_login import login_required, current_user
from .models import Product, Cart, Order
from . import db
import razorpay 

views= Blueprint('views', __name__)

RAZORPAY_API_KEY = "rzp_test_Y72ToO0YEEoOcL"

RAZORPAY_API_TOKEN = "JQ1S6Gy1CWDSy9WKswLPYVvr"



# This is my home page ::
@views.route('/')
def home():
    # for dynamically dispaly our product we need to access product from our Product table::
    items= Product.query.filter_by(flash_sale=True)
    
    return render_template('home.html', items=items, cart = Cart.query.filter_by(customer_link=current_user.id).all()
                        if current_user.is_authenticated else [])



# Create a route for add item to cart::
@views.route('/add_items_to_cart/<int:item_id>', methods=['POST','GET'])
@login_required
def add_items_to_cart(item_id):
    item_to_add = Product.query.get(item_id) # fetches all items from the Product table
    item_exists = Cart.query.filter_by(product_link=item_id, customer_link=current_user.id).first() # check item is exist or not. 
    if item_exists:
        try:
            item_exists.quantity = item_exists.quantity + 1
            db.session.commit()
            flash(f'Quantity of { item_exists.product.product_name } has been added in cart.')
            return redirect(request.referrer)
        except Exception as e:
            print('Item has not been added', e)
            flash(f'Quantity of {item_exists.product.product_name } not added! ')
            return redirect(request.referrer)
        
    # other wise create another instance and add item to Cart:: 
    new_cart_item = Cart()
    new_cart_item.quantity = 1
    new_cart_item.customer_link = current_user.id
    new_cart_item.product_link = item_to_add.id

    try:
        db.session.add(new_cart_item)
        db.session.commit()
        flash(f'{new_cart_item.product.product_name} added to cart successfully!')
    except Exception as e:
        print(" Item has not been added to cart!", e)
        flash(f'{new_cart_item.product.product_name} has not been added to cart.')
        
    return redirect(request.referrer)

# Create a route for dispalying our art item::
@views.route('/cart')
@login_required
def dispalay_cart_items():
    cart = Cart.query.filter_by(customer_link=current_user.id).all()
    amount = 0
    for item in cart:
        # This is actually showing total ammount :
        # Initial amount + (current_price * no.of quantity)::
        amount += float(item.product.current_price) * item.quantity 
    return render_template('cart.html', cart=cart, amount=amount, total=amount+200) # hrer 200 our extra shipping charge

@views.route('/pluscart')
@login_required
def plus_cart():
    if request.method == 'GET':
        cart_id = request.args.get('cart_id')
        cart_item = Cart.query.get(cart_id)
        cart_item.quantity = cart_item.quantity + 1
        db.session.commit()

        cart = Cart.query.filter_by(customer_link=current_user.id).all()

        amount = 0

        for item in cart:
            amount += item.product.current_price * item.quantity

        data = {
            'quantity': cart_item.quantity,
            'amount': amount,
            'total': amount + 200 # with shipping charge
        }

        return jsonify(data)


# Create a route for minus, plus and remove button in cart page::
@views.route('/minuscart')
@login_required
def minus_cart():
    if request.method == 'GET':
        cart_id = request.args.get('cart_id')
        cart_item = Cart.query.get(cart_id)
        cart_item.quantity = cart_item.quantity - 1
        db.session.commit()

        cart = Cart.query.filter_by(customer_link=current_user.id).all()

        amount = 0

        for item in cart:
            amount += item.product.current_price * item.quantity

        data = {
            'quantity': cart_item.quantity,
            'amount': amount,
            'total': amount + 200
        }

        return jsonify(data)


@views.route('/removecart')
@login_required
def remove_cart():
    if request.method == 'GET':
        cart_id = request.args.get('cart_id')
        cart_item = Cart.query.get(cart_id)
        db.session.delete(cart_item)
        db.session.commit()

        cart = Cart.query.filter_by(customer_link=current_user.id).all()

        amount = 0

        for item in cart:
            amount += item.product.current_price * item.quantity

        data = {
            'quantity': cart_item.quantity,
            'amount': amount,
            'total': amount + 200
        }

        return jsonify(data)


# Create another route for place order::
@views.route('/place_order')
@login_required
def place_order():
    customer_cart= Cart.query.filter_by(customer_link=current_user.id).all()

    # If item not present inside customer_cart::
    if not customer_cart:
        print("Card is empty!")
        flash('Your cart is Empty!')
        return redirect('/')

    try:
        # if customer_cart:
        total = sum(float(item.product.current_price) * item.quantity for item in customer_cart)
        total_with_shipping = total + 200
        total_in_paisa= int(total_with_shipping ) * 100

        razorpay_client= razorpay.Client(auth=(RAZORPAY_API_KEY, RAZORPAY_API_TOKEN))
        
        # Now create a razorpay order::
        order_data= {
            'amount': total_in_paisa,
            'currency': 'INR',
            'receipt': f'order_recpt{current_user.id}',
            'payment_capture': 1
        }
        razorpay_order = razorpay_client.order.create(order_data)

        for item in customer_cart:
            new_order= Order()
            new_order.quantity = item.quantity
            new_order.price = item.product.current_price
            new_order.status = 'Created'
            new_order.payment_id = razorpay_order['id']
            new_order.product_link = item.product_link
            new_order.customer_link = item.customer_link
            db.session.add(new_order)

            # Update Product stock:
            product = Product.query.get(item.product_link)
            if product:
                product.in_stock = int(product.in_stock) - item.quantity

                # Remove item from the cart::
            db.session.delete(item)
        db.session.commit()
        print('Order placed succeffully!')
        flash("Order Placed successfully!")
        return redirect('/orders')

    except Exception as e:
        import traceback
        print("Order not placed!", e)
        traceback.print_exc()
        flash('Order not placed')
        return redirect('/')

# create a route for Order::
@views.route('/orders')
@login_required
def orders():
    orders = Order.query.filter_by(customer_link= current_user.id).all()
    return render_template('orders.html', orders=orders)


# Create a route for searching operation::
@views.route('/search_item', methods = ['POST','GET'])
@login_required
def search_item():
    if request.method == 'POST':
        search_query = request.form.get('search_item')
        items = Product.query.filter(Product.product_name.ilike(f'%{search_query}%')).all()
        return render_template('search.html', items=items, cart=Cart.query.filter_by(customer_link=current_user.id).all()
                            if current_user.is_authenticated else [])
    
    return render_template('search.html')
