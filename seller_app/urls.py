from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),          
    path('token/', views.get_walmart_token_view, name='get_walmart_token'), 
    path('sellers_list/',views.sellers_list,name="sellers_list"),
    path('orders/',views.orders_list,name='orders_list')

]
