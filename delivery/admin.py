from django.contrib import admin

from delivery.models import Customer,Restaurant,Item,Cart,CartItem,Order,OrderItem



# Register your models here.

admin.site.register(Customer)
admin.site.register(Restaurant)
admin.site.register(Item)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)








