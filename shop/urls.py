from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Home page
    path('about/', views.about, name='about'),  # About Us page
    path('contact/', views.contact, name='contact'),  # Contact Us page
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),  # Product detail page
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),  # Add to cart
    path('remove_from_cart/<int:product_id>/',views.remove_from_cart, name = 'remove_from_cart'),
    path('cart/', views.view_cart, name='cart'),  # View cart
    path('checkout/', views.checkout, name='checkout'), #checkout
    path('add_to_wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),  # Add to wishlist
    path('wishlist/', views.view_wishlist, name='wishlist'),  # View wishlist
    path('remove_from_wishlist/<int:product_id>/',views.remove_from_wishlist, name = 'remove_from_wishlist'),
    path('add_review/<int:product_id>/', views.add_review, name='add_review'),  # Add review
    path('signup/', views.signup, name='signup'),  # Signup page
    path('login/', views.custom_login, name='login'),  # Login page
    path('logout/', views.custom_logout, name='logout'),  # Logout page
    path('category/<str:category_name>/', views.products_by_category, name='products_by_category'),
    path('search/', views.search_results, name='search_results'),
    path('image-search/', views.image_search, name='image_search'),
    path('update_cart/<int:item_id>/', views.update_cart, name='update_cart'),
    path("category/<str:category>/", views.products_by_category, name="products_by_category"),
]