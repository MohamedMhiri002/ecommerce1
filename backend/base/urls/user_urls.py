from django.urls import path
from base.views import user_views as views


urlpatterns = [
    
    path('login/', views.MyTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('register/', views.registerUser, name='register'),
    path('reset-password/sending-mail/', views.resetPassword, name='reset-password'),
    path('reset-password/reset/', views.resetPasswordUser, name='reset-password-user'),
    path('contact/', views.contactMessage, name='contact'),
    
    path('email-verify/<uidb64>/<token>', views.VerifyEmail.as_view(), name='email-verify'),
    path('email-reset-password/<uidb64>/<token>', views.RedirectResetPassword.as_view(), name='email-reset-password'),
    
    # users
    path('profile/', views.getUserProfile, name='users-profile'),
    path('', views.getUsers, name='users'),
    # path('logout/', views.LogoutView.as_view(), name='auth_logout')
    path('profile/update/', views.updateUserProfile, name="user-profile-update"),
    path('profile/update/<str:pk>', views.updateUserProfileById, name="user-profile-update"),
    path('<str:pk>/', views.getUserById, name="user-profile-by-id"),
    path('delete/<str:pk>/', views.deleteUserById, name="delete-user-by-id"),
    
]