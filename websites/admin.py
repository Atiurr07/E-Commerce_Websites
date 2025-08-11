# This is our admin Pannel where an admin can operate there operation Like,
# add_shop_items, delete_items, shop_items, update_item, view_orders, update_orders et cetra like operation:

from flask import Blueprint, redirect,render_template,send_from_directory, flash,session
from flask_login import login_required, current_user
from .forms import ShoppingItemsForm, OrderForm
from werkzeug.utils import secure_filename
from .models import Product, Order, Customer
from . import db

admin= Blueprint('admin', __name__)

# Create a route for display Images::
# Defines dynamically access the image file:
@admin.route('/media/<path:filename>')
def get_image(filename):
    return send_from_directory('../media', filename)


# Create a route for add items::
@admin.route('/add_shop_items', methods=['GET', 'POST'])
@login_required
def add_shop_items():
    # print("Current user ID", current_user.id)
    if current_user:
        form = ShoppingItemsForm()
        if form.validate_on_submit():
            # then defines the product with details::
            product_name= form.product_name.data
            current_price= form.current_price.data
            previous_price= form.previous_price.data
            in_stock= form.in_stock.data
            flash_sale= form.flash_sale.data

            file= form.product_picture.data

            file_name= secure_filename(file.filename)

            # Save file on a separet folder::
            file_path = f'./media/{file.filename}'

            file.save(file_path) # Now save that file_path

            # For adding new product :: import Product table from our database
            # now storing the New_Items in Product table::
            new_shop_item = Product()
            new_shop_item.product_name = product_name
            new_shop_item.current_price = current_price
            new_shop_item.previous_price = previous_price
            new_shop_item.in_stock = in_stock
            new_shop_item.flash_sale = flash_sale

            new_shop_item.product_picture = file_path

            try:
                db.session.add(new_shop_item)
                db.session.commit()
                flash(f'{product_name} added Successfully!')
                print(" The Item has been added!" )
                return render_template('add_shop_items.html', form=form)
            except Exception as e:
                print(e)
                flash('Item not added.')
                return render_template('add_shop_items.html', form=form)

        return render_template('add_shop_items.html', form=form)
    else:
        
        return render_template('404.html')


# Create another route for Shop-Items::
@admin.route('/shop_items', methods=['POST','GET'])
@login_required
def shop_items():
    if current_user:
        items= Product.query.order_by(Product.date_added).all()
        return render_template('shop_items.html', items=items)
    return render_template('404.html')


# Crearte another routue for update and Delete::

@admin.route('/update_item/<int:item_id>', methods=['POST','GET'])
@login_required
def update_item(item_id):
    if current_user:
        form= ShoppingItemsForm()

        item_to_update = Product.query.get(item_id)

        # first defines what we need to update:: Set placeholder
        form.product_name.render_kw = {'placeholder': item_to_update.product_name}
        form.previous_price.render_kw = {'placeholder': item_to_update.previous_price}
        form.current_price.render_kw = {'placeholder': item_to_update.current_price}
        form.in_stock.render_kw = {'placeholder': item_to_update.in_stock}
        form.flash_sale.render_kw = {'placeholder': item_to_update.flash_sale}

        # Insert or store the updated item or data:
        if form.validate_on_submit():
            product_name= form.product_name.data
            current_price= form.current_price.data
            previous_price= form.previous_price.data
            in_stock= form.in_stock.data
            flash_sale= form.flash_sale.data

            file= form.product_picture.data
            file_name= secure_filename(file.filename)
            file_path= f'./media/{file_name}'

            file.save(file_path)

            # There after update our database:
            # To updating we need our defining render dictonary::
            try:
                Product.query.filter_by(id=item_id).update(dict(
                    product_name= product_name,
                    current_price = current_price,
                    previous_price = previous_price,
                    in_stock = in_stock,
                    flash_sale = flash_sale,
                    product_picture = file_path
                ))

                db.session.commit()
                flash(f'{product_name} updated successfully!')
                print('Product Updated')
                return redirect('/shop_items')
            except Exception as e:
                print('Product not Updated!!',e)
                flash('Items not Updated!!')
                return render_template('update_item.html', form=form)

        return render_template('update_item.html', form=form)
    else:
        return render_template('404.html')


@admin.route('/delete_items/<int:item_id>', methods= ['POST', 'GET'])
@login_required
def delete_items(item_id):
    if current_user:
        try:
            item_to_delete = Product.query.get(item_id)
            db.session.delete(item_to_delete)
            db.session.commit()
            print("Item has been deleted successfully!")
            flash('Item has been deleted successfully!')
            return redirect('/shop_items')
        except Exception as e:
            print('Item not deleted', e)
            flash('Item not deleted!!')
            return redirect('/shop_items')
    else:
        return render_template('404.html')


#Create another route for changing the order status by admin to view::
@admin.route('/view_orders')
@login_required
def view_orders():
    if current_user:
        orders = Order.query.all()
        return render_template('view_orders.html', orders= orders)
    return render_template('404.html')

# Create a route for see updated order ::
@admin.route('/update_orders/<int:order_id>', methods= ["GET", "POST"])
@login_required
def update_orders(order_id):
    if current_user:
        form = OrderForm()

        order = Order.query.get(order_id)


        if form.validate_on_submit():
            status = form.order_status.data
            order.status= status

            try:
                db.session.commit()
                flash(f'Order {order_id} Updated Successfully!')
                return redirect('/view_orders')
            except Exception as e:
                print(e)
                flash(f'Order {order_id} has not been Updated!')
                return redirect('/view_orders')

        return render_template('update_orders.html', form=form)
    return render_template('404.html')

# Now create a route for dispalying updated order by admin on customer site::
@admin.route('/customer')
@login_required
def dispaly_customers():
    if current_user:
        customer = Customer.query.all()
        return render_template('customer.html', customer=customer)
    return render_template('404.html')

# Create a Admin Pannel::
@admin.route('/admin_page')
@login_required
def admin_page():
    if current_user:
        return render_template('admin.html')
    return render_template('404.html')