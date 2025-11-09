from django.contrib import admin
from .models import Product, Cart, Wishlist, Review

admin.site.register(Product)
admin.site.register(Cart)
admin.site.register(Wishlist)
admin.site.register(Review)


class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'subcategory', 'price')

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "subcategory":
            category = request.GET.get('category')
            # Adjust subcategories dynamically based on category if needed
        return super().formfield_for_choice_field(db_field, request, **kwargs)