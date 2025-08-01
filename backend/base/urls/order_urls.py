from django.urls import path
from base.views import order_views as views


urlpatterns = [
    path('add/', views.addOrderItems, name="orders-add"),
    path('allorders/', views.getAllOrders, name="orders"),
    path('<str:pk>/', views.getOrderById, name="user-order"),
    path('user/orders/', views.getAllOrdersByUser, name="user-orders"),
    path('<str:pk>/pay/', views.updateOrderToPaid, name="update-order-payment"),
    path('<str:pk>/modify/', views.modifyOrderById, name="update-order"),
    path('<str:pk>/delete/', views.deleteOrderById, name="delete-order"),
]