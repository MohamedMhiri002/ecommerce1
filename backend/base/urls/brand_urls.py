from django.urls import path
from base.views import brand_views as views


urlpatterns = [

    # Categories
    path('', views.getBrands, name='brands'),
    path('add/', views.createBrand, name='add-brand'),

    path('update/<str:pk>/', views.updateBrandById, name='brand_by_id'),
    
    path('<str:pk>/', views.getBrandById, name='brand_by_id'),
    path('delete/<str:pk>/', views.deleteBrandById, name='brand_by_id'),
    
   
]