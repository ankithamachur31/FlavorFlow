
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.hashers import make_password, check_password, identify_hasher
from django.contrib.auth import logout
from delivery.models import Customer, Restaurant, Item ,Cart,CartItem
from django.db.models import Q

import razorpay
import requests

from functools import wraps
import logging

from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.http import JsonResponse

from delivery.models import (
    Customer,
    Restaurant,
    Item,
    Cart,
    CartItem,
    Order,
    OrderItem
)

logger = logging.getLogger(__name__)


def admin_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.session.get('user_role') != 'admin':
            return redirect('open_signin')
        return view(request, *args, **kwargs)
    return wrapper


def customer_required(view):
    """Only let the logged-in customer open their own pages."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if (
            request.session.get('user_role') != 'customer' or
            request.session.get('username') != kwargs.get('username')
        ):
            return redirect('open_signin')
        return view(request, *args, **kwargs)
    return wrapper


def index(request):
    return render(request, 'delivery/index.html')


@admin_required
def admin_home(request):
    return render(request, 'delivery/admin_home.html')


def open_signup(request):
    return render(request, 'delivery/signup.html')


def open_signin(request):
    return render(request, 'delivery/signin.html')

def customer_logout(request):
    request.session.flush()
    return redirect('open_signin')


def admin_logout(request):
    logout(request)
    return redirect('open_signin')


# SIGNUP
def signup(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')

        if username.lower() == 'admin':
            return HttpResponse("That username is reserved.")

        if Customer.objects.filter(username=username).exists():
            return HttpResponse("Duplicate Username!!")

        Customer.objects.create(
            username=username,
            password=make_password(password),
            email=email,
            mobile=mobile,
            address=address
        )

        return redirect('open_signin')

    return render(request, 'delivery/signup.html')


# SIGNIN
def is_hashed(value):
    try:
        identify_hasher(value)
        return True
    except ValueError:
        return False


def signin(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            customer = Customer.objects.get(username=username)

            # Verify hashed password
            if check_password(password, customer.password):
                password_valid = True

            # Support existing plain-text passwords temporarily
            elif not is_hashed(customer.password) and customer.password == password:
                customer.password = make_password(password)
                customer.save()
                password_valid = True

            else:
                password_valid = False

            if not password_valid:
                return render(request, 'delivery/signin.html', {
                    'error': 'Invalid username or password.'
                })

            # Start a fresh session after successful authentication
            request.session.cycle_key()

            # Admin login
            if username == 'admin':

                request.session['username'] = customer.username
                request.session['user_role'] = 'admin'

                return redirect('admin_home')

            # Customer login
            else:

                request.session['username'] = customer.username
                request.session['user_role'] = 'customer'

                restaurantList = Restaurant.objects.all()

                return render(
                    request,
                    'delivery/customer_home.html',
                    {
                        "restaurantList": restaurantList,
                        "username": username
                    }
                )

        except Customer.DoesNotExist:
            return render(request, 'delivery/signin.html', {
                'error': 'Invalid username or password.'
            })

    return render(request, 'delivery/signin.html')



# ADD RESTAURANT
@admin_required
def open_add_restaurant(request):
    return render(request, 'delivery/add_restaurant.html')


@admin_required
def add_restaurant(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')

        if Restaurant.objects.filter(name=name).exists():
            return HttpResponse("Duplicate restaurant!")

        Restaurant.objects.create(
            name=name,
            picture=picture,
            cuisine=cuisine,
            rating=rating
        )

        return redirect('open_show_restaurants')

    return redirect('open_add_restaurant')


# SHOW RESTAURANTS
@admin_required
def open_show_restaurants(request):

    restaurantList = Restaurant.objects.all()

    return render(
        request,
        'delivery/show_restaurants.html',
        {'restaurantList': restaurantList}
    )


# UPDATE RESTAURANT
@admin_required
def open_update_restaurant(request, restaurant_id):

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    return render(
        request,
        'delivery/update_restaurant.html',
        {'restaurant': restaurant}
    )


@admin_required
def update_restaurant(request, restaurant_id):

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    if request.method == 'POST':

        restaurant.name = request.POST.get('name')
        restaurant.picture = request.POST.get('picture')
        restaurant.cuisine = request.POST.get('cuisine')
        restaurant.rating = request.POST.get('rating')

        restaurant.save()

        return redirect('open_show_restaurants')

    return redirect(
        'open_update_restaurant',
        restaurant_id=restaurant_id
    )


# DELETE RESTAURANT
@admin_required
def delete_restaurant(request, restaurant_id):

    if request.method != 'POST':
        return HttpResponse("Invalid request method!", status=405)

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    restaurant.delete()

    return redirect('open_show_restaurants')


# OPEN MENU MANAGEMENT
@admin_required
def open_update_menu(request, restaurant_id):

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    itemList = restaurant.items.all()

    return render(
        request,
        'delivery/update_menu.html',
        {
            'itemList': itemList,
            'restaurant': restaurant
        }
    )


# ADD MENU ITEM
@admin_required
def update_menu(request, restaurant_id):

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    if request.method == 'POST':

        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        vegeterian = request.POST.get('vegeterian') == 'on'
        picture = request.POST.get('picture')

        if Item.objects.filter(
            restaurant=restaurant,
            name=name
        ).exists():

            return HttpResponse("Duplicate item!")

        Item.objects.create(
            restaurant=restaurant,
            name=name,
            description=description,
            price=price,
            vegeterian=vegeterian,
            picture=picture
        )

        return redirect(
            'open_update_menu',
            restaurant_id=restaurant_id
        )

    return redirect(
        'open_update_menu',
        restaurant_id=restaurant_id
    )



# CUSTOMER MENU
@customer_required
def view_menu(request, restaurant_id, username):

    restaurant = get_object_or_404(Restaurant, id=restaurant_id)

    # Get all food items for this restaurant
    itemList = restaurant.items.all()

    # SEARCH BY FOOD NAME OR DESCRIPTION
    search_query = request.GET.get('q', '').strip()

    if search_query:
        itemList = itemList.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # FILTER BY FOOD TYPE
    food_type = request.GET.get('food_type', '')

    if food_type == 'veg':
        itemList = itemList.filter(vegeterian=True)

    elif food_type == 'nonveg':
        itemList = itemList.filter(vegeterian=False)

    # FILTER BY MINIMUM PRICE
    min_price = request.GET.get('min_price', '').strip()

    if min_price:
        try:
            itemList = itemList.filter(price__gte=float(min_price))
        except ValueError:
            min_price = ''

    # FILTER BY MAXIMUM PRICE
    max_price = request.GET.get('max_price', '').strip()

    if max_price:
        try:
            itemList = itemList.filter(price__lte=float(max_price))
        except ValueError:
            max_price = ''

    # SORT BY PRICE
    sort_by = request.GET.get('sort', '')

    if sort_by == 'price_low':
        itemList = itemList.order_by('price')

    elif sort_by == 'price_high':
        itemList = itemList.order_by('-price')

    else:
        itemList = itemList.order_by('name')

    return render(
        request,
        'delivery/customer_menu.html',
        {
            'itemList': itemList,
            'restaurant': restaurant,
            'username': username,
            'search_query': search_query,
            'food_type': food_type,
            'min_price': min_price,
            'max_price': max_price,
            'sort_by': sort_by,
            'item_count': itemList.count()
        }
    )



# ADD TO CART
@customer_required
def add_to_cart(request, item_id, username):
    if request.method == 'POST':
        item = get_object_or_404(Item, id=item_id)
        customer = get_object_or_404(Customer, username=username)

        cart, created = Cart.objects.get_or_create(customer=customer)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            item=item
        )

        if not created:
            cart_item.quantity += 1
            cart_item.save()

        return redirect(
            'view_menu',
            restaurant_id=item.restaurant.id,
            username=username
        )

    return HttpResponse('Invalid request method!', status=405)


# VIEW CART
@customer_required
def view_cart(request, username):
    customer = get_object_or_404(Customer, username=username)

    cart, created = Cart.objects.get_or_create(customer=customer)

    cartItemList = cart.cart_items.select_related(
        'item',
        'item__restaurant'
    )

    return render(
        request,
        'delivery/cart.html',
        {
            'username': username,
            'cart': cart,
            'cartItemList': cartItemList,
            'total': cart.total_price(),
            'total_quantity': cart.total_quantity()
        }
    )


# UPDATE ITEM QUANTITY
@customer_required
def update_cart_quantity(request, cart_item_id, username):
    if request.method == 'POST':
        customer = get_object_or_404(Customer, username=username)

        cart_item = get_object_or_404(
            CartItem,
            id=cart_item_id,
            cart__customer=customer
        )

        action = request.POST.get('action')

        if action == 'increase':
            cart_item.quantity += 1
            cart_item.save()

        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()

        return redirect('view_cart', username=username)

    return HttpResponse('Invalid request method!', status=405)


# REMOVE ITEM FROM CART
@customer_required
def remove_from_cart(request, cart_item_id, username):
    if request.method == 'POST':
        customer = get_object_or_404(Customer, username=username)

        cart_item = get_object_or_404(
            CartItem,
            id=cart_item_id,
            cart__customer=customer
        )

        cart_item.delete()

        return redirect('view_cart', username=username)

    return HttpResponse('Invalid request method!', status=405)


# CLEAR ENTIRE CART
@customer_required
def clear_cart(request, username):
    if request.method == 'POST':
        customer = get_object_or_404(Customer, username=username)

        cart = Cart.objects.filter(customer=customer).first()

        if cart:
            cart.cart_items.all().delete()

        return redirect('view_cart', username=username)

    return HttpResponse('Invalid request method!', status=405)


# CUSTOMER HOME
@customer_required
def customer_home(request, username):
    customer = get_object_or_404(Customer, username=username)

    restaurantList = Restaurant.objects.all()

    return render(
        request,
        'delivery/customer_home.html',
        {
            'username': customer.username,
            'restaurantList': restaurantList
        }
    )

@customer_required
def checkout(request, username):

    if (
        request.session.get('username') != username or
        request.session.get('user_role') != 'customer'
    ):
        return redirect('open_signin')

    customer = get_object_or_404(Customer, username=username)

    cart = Cart.objects.filter(customer=customer).first()

    if not cart or not cart.cart_items.exists():
        return render(request, 'delivery/checkout.html', {
            'error': 'Your cart is empty!',
            'username': username
        })

    cart_items = cart.cart_items.select_related('item')

    # Calculate amount using the current database prices.
    total_price = sum(
        Decimal(str(cart_item.item.price)) * cart_item.quantity
        for cart_item in cart_items
    )

    total_price = total_price.quantize(Decimal('0.01'))

    amount_in_paise = int(total_price * 100)

    if amount_in_paise < 100:
        return render(request, 'delivery/checkout.html', {
            'error': 'The minimum payment amount is ₹1.',
            'username': username
        })

    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        return HttpResponse(
            'Razorpay API keys are not configured.',
            status=500
        )

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    # Create a Razorpay order.
    try:
        razorpay_order = client.order.create({
            'amount': amount_in_paise,
            'currency': 'INR'
        })
    except (
        razorpay.errors.BadRequestError,
        razorpay.errors.GatewayError,
        razorpay.errors.ServerError,
        requests.RequestException
    ):
        logger.exception('Could not create Razorpay order')
        return render(request, 'delivery/checkout.html', {
            'error': 'Payment could not be started. Please try again.',
            'username': username
        })

    # Save our own order, with exactly the items being charged.
    with transaction.atomic():
        order = Order.objects.create(
            customer=customer,
            delivery_address=customer.address,
            total_amount=total_price,
            razorpay_order_id=razorpay_order['id']
        )

        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                item=cart_item.item,
                item_name=cart_item.item.name,
                quantity=cart_item.quantity,
                unit_price=Decimal(
                    str(cart_item.item.price)
                ).quantize(Decimal('0.01'))
            )

    return render(request, 'delivery/checkout.html', {
        'username': username,
        'customer': customer,
        'cart_items': cart_items,
        'total_price': total_price,
        'amount_in_paise': amount_in_paise,
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'razorpay_order_id': razorpay_order['id'],
        'order': order
    })

@customer_required
def verify_payment(request, username):

    if request.method != 'POST':
        return HttpResponse('Invalid request method!', status=405)

    if (
        request.session.get('username') != username or
        request.session.get('user_role') != 'customer'
    ):
        return redirect('open_signin')

    customer = get_object_or_404(Customer, username=username)

    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    if not all([
        razorpay_order_id,
        razorpay_payment_id,
        razorpay_signature
    ]):
        return HttpResponse('Payment details are incomplete.', status=400)

    order = get_object_or_404(
        Order,
        customer=customer,
        razorpay_order_id=razorpay_order_id
    )

    if order.payment_status == 'Paid':
        return redirect('orders', username=username)

    client = razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )

    try:

        client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        })

        with transaction.atomic():

            # Lock the order while updating it.
            order = Order.objects.select_for_update().get(
                id=order.id,
                customer=customer
            )

            if order.payment_status != 'Paid':

                order.razorpay_payment_id = razorpay_payment_id
                order.payment_status = 'Paid'
                order.status = 'Placed'
                order.save()

                # Remove only what was paid for from the cart.
                for order_item in order.order_items.all():
                    cart_item = CartItem.objects.filter(
                        cart__customer=customer,
                        item_id=order_item.item_id
                    ).first()

                    if not cart_item:
                        continue

                    if cart_item.quantity > order_item.quantity:
                        cart_item.quantity -= order_item.quantity
                        cart_item.save()
                    else:
                        cart_item.delete()

        return redirect('orders', username=username)

    except razorpay.errors.SignatureVerificationError:

        order.payment_status = 'Failed'
        order.save(update_fields=['payment_status'])

        return HttpResponse(
            'Payment verification failed.',
            status=400
        )

@customer_required
def orders(request, username):

    # Verify that the logged-in customer matches the URL username.
    if (
        request.session.get('username') != username or
        request.session.get('user_role') != 'customer'
    ):
        return redirect('open_signin')

    customer = get_object_or_404(Customer, username=username)

    # Retrieve this customer's orders, newest first.
    order_list = Order.objects.filter(
        customer=customer,
        payment_status='Paid'
    ).prefetch_related(
        'order_items'
    ).order_by('-created_at')

    return render(
        request,
        'delivery/orders.html',
        {
            'username': username,
            'order_list': order_list
        }
    )
