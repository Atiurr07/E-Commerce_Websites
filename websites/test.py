import razorpay

RAZORPAY_API_KEY = "rzp_test_Y72ToO0YEEoOcL"

RAZORPAY_API_TOKEN = "JQ1S6Gy1CWDSy9WKswLPYVvr"

# Initialize Razorpay client::
client= razorpay.Client(auth=(RAZORPAY_API_KEY, RAZORPAY_API_TOKEN))

# create an order::
order_data= {
    'amount':10000,
    'currency': 'INR',
    'receipt': 'order_recepit_11',
    'payment_capture': 1
}

order= client.order.create(data= order_data)
print("Order created successfully!:")
print(order)



