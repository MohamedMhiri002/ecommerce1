from django.db import models
from django.contrib.auth.models import User



# Create your models here.

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,null=True, related_name="user_profile")
    avatar = models.ImageField(null=True, blank=True, default='default.png') # or whatever
    address =models.CharField(max_length=250, null=True, blank=True)
    city = models.CharField(max_length=250, null=True, blank=True)
    postalCode = models.CharField(max_length=250, null=True, blank=True)
    country = models.CharField(max_length=250, null=True, blank=True)
    phone = models.IntegerField(blank=True, null=True, default=0)
    
    def __str__(self):
        return self.user.email


class Category(models.Model):
    name = models.CharField(max_length=250, null=True, blank=True)
    image = models.ImageField(null=True, blank=True)
    def __str__(self):
        return self.name

class Brand(models.Model):
    name= models.CharField(max_length=250, null=True, blank=True)
    image = models.ImageField(null=True, blank=True)
    def __str__(self):
        return self.name


class Product(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=250, null=True, blank=True)
    
    # brand =models.CharField(max_length=250, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name="category_product")
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, related_name="brand_product")
    
    description = models.TextField(blank=True, null=True)
    badge =models.CharField(max_length=250, null=True, blank=True)
    rating = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    numReviews = models.IntegerField(blank=True, null=True, default=0)
    # oldPrice = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    # price = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    # quantitySelled = models.IntegerField(blank=True, null=True, default=0)
    # discount = models.IntegerField(blank=True, null=True, default=0)
    # countInStock = models.IntegerField(blank=True, null=True, default=0)
    
    createdAt = models.DateTimeField(auto_now_add=True)
    _id = models.AutoField(primary_key=True, editable=False)
    
    #Gonna return the name of the product in the database
    def __str__(self):
        return self.name

# set_null we are not gonna delete the child element when parent got deleted

class SizeQtyPrice(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True,related_name="product_size_qty_price") 
    size = models.CharField(max_length=250, null=True, blank=True)
    price = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    countInStock = models.IntegerField(blank=True, null=True, default=0)
    quantitySelled = models.IntegerField(blank=True, null=True, default=0)
    discount = models.IntegerField(blank=True, null=True, default=0)
    
    def __str__(self):
        return self.size

class Properties(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True,related_name="product_properties") 
    name = models.CharField(max_length=250, null=True, blank=True)
    value = models.CharField(max_length=250, null=True, blank=True)
    
    def __str__(self):
        return self.name


class Images(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, null=True,related_name="product_images") 
    image = models.ImageField(null=True, blank=True)
    
    

    
class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name="product_review")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=250, null=True, blank=True)
    rating = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    comment = models.TextField(blank=True, null=True)
    createdAt = models.DateTimeField(auto_now_add=True)
    _id = models.AutoField(primary_key=True, editable=False)
    
    def __str__(self):
        return str(self.rating)
    

    
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    payementMethod = models.CharField(max_length=250, null=True, blank=True)
    taxPrice = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    shippingPrice =models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    totlaPrice = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    isPaid = models.BooleanField(default=False)
    paidAt = models.DateTimeField(auto_now_add=False, null=True, blank=True)
    isDelivered = models.BooleanField(default=False)
    deliveredAt = models.DateTimeField(auto_now_add=False, null=True, blank=True)
    createdAt = models.DateTimeField(auto_now_add=True)
    _id = models.AutoField(primary_key=True, editable=False)
    
    def __str__(self):
        return str(self.createdAt)
    

class OrderItem(models.Model):
    product =  models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    order =  models.ForeignKey(Order, on_delete=models.CASCADE, null=True)
    size = models.ForeignKey(SizeQtyPrice, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=250, null=True, blank=True)
    qty = models.IntegerField(blank=True, null=True, default=0)
    price = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    image = models.ImageField(null=True, blank=True)
    _id = models.AutoField(primary_key=True, editable=False)
    
    def __str__(self):
        return str(self.name)
    
    
class ShippingAddress(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    shippingPrice = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    _id = models.AutoField(primary_key=True, editable=False)
    
    def __str__(self):
        return self.address