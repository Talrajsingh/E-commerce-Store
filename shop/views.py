from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Product, Cart, Wishlist, Review
from django.contrib import messages
from PIL import Image
import os
import json
from scipy.spatial.distance import cosine
from keras.applications.mobilenet_v2 import MobileNetV2, preprocess_input
from keras.preprocessing import image as keras_image
import numpy as np
import tempfile
from django.http import JsonResponse
from decimal import Decimal
from django.views.decorators.http import require_POST
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'


# Load MobileNet model once for feature extraction
feature_model = MobileNetV2(weights='imagenet', include_top=False, pooling='avg')


def get_image_features(img_path):
    img = keras_image.load_img(img_path, target_size=(224, 224))
    x = keras_image.img_to_array(img)
    x = np.expand_dims(x, axis=0)
    x = preprocess_input(x)
    features = feature_model.predict(x)[0]
    return np.array(features)


# --- Homepage ---
def home(request):
    products = Product.objects.all()[:6]
    categories = Product.CATEGORY_CHOICES
    return render(request, 'shop/home.html', {'products': products, 'categories': categories})


# --- Products by Category ---
def products_by_category(request, category_name):
    subcategory_name = request.GET.get('subcategory')

    if subcategory_name:
        products = Product.objects.filter(category=category_name, subcategory=subcategory_name)
    else:
        products = Product.objects.filter(category=category_name)

    subcategories_map = {
        'Electronics': ['Phones', 'TVs', 'Laptops', 'Irons', 'Headphones'],
        'Fashion': ['Men Clothing', 'Women Clothing', 'Shoes'],
        'Home & Furniture': ['Kitchen', 'Decor', 'Furniture'],
    }

    subcategories = subcategories_map.get(category_name, [])
    categories = Product.CATEGORY_CHOICES

    return render(request, 'shop/products_by_category.html', {
        'products': products,
        'selected_category': category_name,
        'selected_subcategory': subcategory_name,
        'categories': categories,
        'subcategories': subcategories,
    })


# --- About & Contact ---
def about(request):
    return render(request, 'shop/about.html')


def contact(request):
    return render(request, 'shop/contact.html')


# --- Product Detail ---
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = Review.objects.filter(product=product)
    return render(request, 'shop/product_detail.html', {'product': product, 'reviews': reviews})


# --- Cart ---
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart')

@login_required
@require_POST
def update_cart(request, item_id):
    try:
        cart_item = Cart.objects.get(id=item_id, user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            quantity = 1
        cart_item.quantity = quantity
        cart_item.save()

        # Recalculate totals
        cart_items = Cart.objects.filter(user=request.user)
        subtotal = sum(item.product.price * item.quantity for item in cart_items)
        shipping = Decimal('50.00')
        tax = subtotal * Decimal('0.1')
        total = subtotal + shipping + tax

        return JsonResponse({
            'success': True,
            'subtotal': float(subtotal),
            'shipping': float(shipping),
            'tax': float(tax),
            'total': float(total),
        })
    except Cart.DoesNotExist:
        return JsonResponse({'success': False})

@login_required
def remove_from_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Cart.objects.filter(user=request.user, product=product).delete()
    return redirect('cart')

@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)

    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    shipping = Decimal('50.00')  # example flat shipping
    tax = subtotal * Decimal('0.1')  # 10% tax
    total = subtotal + shipping + tax

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'subtotal': round(subtotal, 2),
        'shipping': round(shipping, 2),
        'tax': round(tax, 2),
        'total': round(total, 2),
    })



@login_required
def checkout(request):
    return render(request, 'shop/checkout.html')


# --- Wishlist ---
@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    return redirect('wishlist')


@login_required
def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    return redirect('wishlist')


@login_required
def view_wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, 'shop/wishlist.html', {'wishlist_items': wishlist_items})


# --- Reviews ---
@login_required
def add_review(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        comment = request.POST.get('comment')
        rating = request.POST.get('rating')
        Review.objects.create(user=request.user, product=product, comment=comment, rating=rating)
        return redirect('product_detail', product_id=product_id)


# --- User Authentication ---
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            return render(request, 'shop/signup.html', {'error': 'Password do not match'})
        if User.objects.filter(username=username).exists():
            return render(request, 'shop/signup.html', {'error': 'Username already taken'})

        user = User.objects.create_user(username=username, password=password1)
        login(request, user)
        request.session['frontend_logged_in'] = True
        return redirect('home')

    return render(request, 'shop/signup.html')


def custom_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            request.session['frontend_logged_in'] = True
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'shop/login.html')


def custom_logout(request):
    logout(request)
    request.session.flush()
    return redirect('home')


# --- Image Search ---
def image_search(request):
    filtered_products = []

    if request.method == "POST" and request.FILES.get('image'):
        uploaded_image = request.FILES['image']

        # Save temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
            for chunk in uploaded_image.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        uploaded_features = get_image_features(tmp_path)

        all_products = Product.objects.exclude(feature_vector__isnull=True)

        threshold = 0.65  # adjust if needed
        for product in all_products:
            product_features = np.array(json.loads(product.feature_vector))
            similarity = 1 - cosine(uploaded_features, product_features)
            if similarity >= threshold:
                filtered_products.append(product)

    return render(request, 'shop/image_search.html', {'products': filtered_products})


def search_results(request):
    products = []
    if request.method == 'POST':
        query = request.POST.get('query', '').strip()
        uploaded_image = request.FILES.get('image')

        if query:
            products = Product.objects.filter(name__icontains=query)

        elif uploaded_image:
            # Save uploaded image temporarily
            upload_dir = 'media/uploads'
            os.makedirs(upload_dir, exist_ok=True)
            image_path = os.path.join(upload_dir, uploaded_image.name)

            with open(image_path, 'wb+') as dest:
                for chunk in uploaded_image.chunks():
                    dest.write(chunk)

            uploaded_features = get_image_features(image_path)
            all_products = Product.objects.exclude(feature_vector__isnull=True)

            threshold = 0.80  # for exact match
            for product in all_products:
                product_features = np.array(json.loads(product.feature_vector))
                similarity = 1 - cosine(uploaded_features, product_features)
                print(product.name, similarity)  # Debug
                if similarity >= threshold:
                    products.append(product)

    return render(request, 'shop/search_results.html', {'products': products})
