from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from .models import Product, Images, Properties, Category, UserProfile, ShippingAddress, Order, OrderItem, Review, Brand, SizeQtyPrice

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'
        
class ImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Images
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = '__all__'
        depth = 1

class PropertiesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Properties
        fields = '__all__'
        
class SizeQtyPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SizeQtyPrice
        fields = '__all__'
        
class ReviewSerializer(serializers.ModelSerializer):
    userProfile = serializers.SerializerMethodField()
    def get_userProfile(self, review):
        return UserProfileSerializer(review.user.user_profile, many=False).data
    class Meta:
        model = Review
        fields = '__all__'
        depth = 1
        
        
class ProductSerializer(serializers.ModelSerializer):
    images = serializers.SerializerMethodField()
    properties = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    sizesQtyPrices = serializers.SerializerMethodField()
    # category = CategorySerializer(many=True, read_only=True)
    def get_images(self, product):
        return ImagesSerializer(product.product_images.all(), many=True).data
    
    def get_properties(self, product):
        return PropertiesSerializer(product.product_properties.all(), many=True).data
    
    def get_sizesQtyPrices(self, product):
        return SizeQtyPriceSerializer(product.product_size_qty_price.all(), many=True).data
    
    def get_reviews(self, product):
        return ReviewSerializer(product.product_review.all(), many=True).data
    
    class Meta:
        model = Product
        fields = '__all__'
        depth = 1
        
class CategorySerializer(serializers.ModelSerializer):
    products = serializers.SerializerMethodField()
    
    def get_products(self, category):
        return ProductSerializer(category.category_product.all(), many=True).data
        
    class Meta:
        model = Category
        fields = '__all__'

class BrandSerializer(serializers.ModelSerializer):
    products = serializers.SerializerMethodField()
    
    def get_products(self, brand):
        return ProductSerializer(brand.brand_product.all(), many=True).data
        
    class Meta:
        model = Brand
        fields = '__all__'

class UserSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField(read_only=True)
    _id = serializers.SerializerMethodField(read_only=True)
    isAdmin = serializers.SerializerMethodField(read_only=True)
    isActive = serializers.SerializerMethodField(read_only=True)
    userProfile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id','_id', 'username', 'email', 'name', 'isAdmin', 'userProfile', 'isActive']
        depth = 1
         
    def get__id(self, obj):
        return obj.id
    
    def get_isAdmin(self, obj):
        return obj.is_staff
    
    def get_isActive(self, obj):
        return obj.is_active
    
    def get_name(self, obj):
        name = obj.first_name
        if name == '':
            name = obj.email
        return name
    
    def get_userProfile(self, userProfile):
        return UserProfileSerializer(userProfile.user_profile, many=False).data
        
     
    
class UserSerializerWithToken(UserSerializer):
    token = serializers.SerializerMethodField(read_only=True)
    userProfile = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id','_id', 'username', 'email', 'name', 'isAdmin', 'token', 'userProfile', 'isActive']
        
    def get_token(self, obj):
        token = RefreshToken.for_user(obj)
        return str(token.access_token)
    
    def get_userProfile(self, userProfile):
        return UserProfileSerializer(userProfile.user_profile, many=False).data
    
class OrderSerializer(serializers.ModelSerializer):
    orderItems = serializers.SerializerMethodField()
    user = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = '__all__'

    def get_orderItems(self, orderItems):
        return OrderItemSerializer(orderItems.orderitem_set.all(), many=True).data
    
    def get_user(self, user):
        return UserSerializer(user.user, many=False).data




class ShippingAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingAddress
        fields = '__all__'