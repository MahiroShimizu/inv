from django.urls import path
from . import views

urlpatterns = [
    path('', views.ItemListView.as_view(), name='item_list'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('create/', views.ItemCreateView.as_view(), name='create'),
    path('inquiry/', views.InquiryView.as_view(), name='inquiry'),
    path('takeout/<int:pk>/', views.ItemTakeOutView.as_view(), name='takeout'),
]
