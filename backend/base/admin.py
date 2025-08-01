from django.contrib import admin
from django.contrib.auth.models import User
from .models import Category, Product, Properties, Images, Review, Order, OrderItem, ShippingAddress, UserProfile, Brand, SizeQtyPrice

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    class Meta:
        model = Brand
        fields = '__all__'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    class Meta:
        model = Category
        fields = '__all__'

class UserProfileAdmin(admin.StackedInline):
    model = UserProfile

class ProductImagesAdmin(admin.StackedInline):
    model = Images

class ProductPropertiesAdmin(admin.StackedInline):
    model = Properties
class ProductSizeQtyPriceAdmin(admin.StackedInline):
    model = SizeQtyPrice

class OrderItemAdmin(admin.StackedInline):
    model = OrderItem

class ReviewItemAdmin(admin.StackedInline):
    model = Review

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemAdmin]
    
    class Meta:
        model = Order
        fields = '__all__'
        

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImagesAdmin, ProductPropertiesAdmin, ReviewItemAdmin, ProductSizeQtyPriceAdmin]
    
    class Meta:
        model = Product
        fields = '__all__'


     
@admin.register(Images)
class ProductImagesAdmin(admin.ModelAdmin):
    pass

@admin.register(Properties)
class ProductPropertiesAdmin(admin.ModelAdmin):
    pass
@admin.register(SizeQtyPrice)
class ProductSizeQtyPriceAdmin(admin.ModelAdmin):
    pass

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    pass

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    pass