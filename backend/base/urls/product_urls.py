from django.urls import path
from base.views import product_views as views


urlpatterns = [
    
    # products
    path('', views.getProducts, name='products'),
    path('best-seller/products/', views.getBestSellerProducts, name='products-best-seller'),
    path('most-recent/products/', views.getMostRecentProducts, name='products-most-recent'),
    path('most-popular/products/', views.getMostPopularProducts, name='products-most-popular'),
    path('<str:pk>/', views.getProduct, name='product'),
    path('category/<str:pk>/', views.getProductByCategoryId, name='products-category'),
    path('brand/<str:pk>/', views.getProductsByBrand, name='products-brand'),
    # path('brands/footer/', views.getBestSellerBrands, name='products-footer'),
    path('product/add/', views.addProduct, name='add-product'),
    path('product/delete/<str:pk>/', views.deleteProductById, name='delete-product'),
    path('product/update/<str:pk>/', views.updateProductById, name='update-product'),
    
]