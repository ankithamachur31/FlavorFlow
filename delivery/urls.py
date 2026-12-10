from django.urls import path
from delivery import assistant, views


urlpatterns = [
    path('', views.index, name='index'),
    path('admin_home', views.admin_home, name='admin_home'),
    path('admin_logout', views.admin_logout, name='admin_logout'),
    path('open_signup', views.open_signup, name='open_signup'),
    path('open_signin', views.open_signin, name='open_signin'),
    path('customer_logout', views.customer_logout, name='customer_logout'),
    path('signup', views.signup, name='signup'),
    path('signin', views.signin, name='signin'),
    path('open_add_restaurant', views.open_add_restaurant, name='open_add_restaurant'),
    path('add_restaurant', views.add_restaurant, name='add_restaurant'),
    path('open_show_restaurants', views.open_show_restaurants, name='open_show_restaurants'),
    path('open_update_restaurant/<int:restaurant_id>', views.open_update_restaurant, name='open_update_restaurant'),
    path('update_restaurant/<int:restaurant_id>', views.update_restaurant, name='update_restaurant'),
    path('delete_restaurant/<int:restaurant_id>', views.delete_restaurant, name='delete_restaurant'),
    path('open_update_menu/<int:restaurant_id>', views.open_update_menu, name='open_update_menu'),
    path('update_menu/<int:restaurant_id>', views.update_menu, name='update_menu'),
    path('view_menu/<int:restaurant_id>/<str:username>', views.view_menu, name='view_menu'),
    path('assistant/<int:restaurant_id>/<str:username>', assistant.dish_assistant, name='dish_assistant'),
    path('add_to_cart/<int:item_id>/<str:username>', views.add_to_cart, name='add_to_cart'),
    path('view_cart/<str:username>', views.view_cart, name='view_cart'),
    path('update_cart_quantity/<int:cart_item_id>/<str:username>', views.update_cart_quantity, name='update_cart_quantity'),
    path('remove_from_cart/<int:cart_item_id>/<str:username>', views.remove_from_cart, name='remove_from_cart'),
    path('clear_cart/<str:username>', views.clear_cart, name='clear_cart'),
    path('customer_home/<str:username>', views.customer_home, name='customer_home'),
    path('checkout/<str:username>/',views.checkout, name='checkout'),
    path('verify-payment/<str:username>/',views.verify_payment,name='verify_payment'),
    path('orders/<str:username>/',views.orders,name='orders'),

]