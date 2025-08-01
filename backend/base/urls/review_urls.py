from django.urls import path
from base.views import review_views as views


urlpatterns = [
    
    path('add/', views.addReview, name='add-review'),
    path('product/<str:pk>/', views.getReviewsByProduct, name='get-reviews'),
    path('delete/<str:pk>/', views.deleteReviewById, name='delete-reviews'),
    
]