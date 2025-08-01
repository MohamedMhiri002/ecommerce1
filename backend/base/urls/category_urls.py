from django.urls import path
from base.views import category_views as views


urlpatterns = [

    # Categories
    path('', views.getCategories, name='categories'),
    path('add/', views.createCategory, name='add-categories'),

    path('update/<str:pk>/', views.updateCategoryById, name='category_by_id'),
    
    path('<str:pk>/', views.getCategoryById, name='category_by_id'),
    path('delete/<str:pk>/', views.deleteCategoryById, name='category_by_id'),
    
   
]