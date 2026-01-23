from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),          
    path('token/', views.get_walmart_token_view, name='get_walmart_token'), 
    path('orders/',views.orders_list,name='orders_list'),   
    path("order_detail/<str:purchase_order_id>/",views.order_detail,name='order_detail'),
    path("items_list/",views.items_list,name='items_list'),
    path("inventory_list/",views.inventory_list,name='inventory_list'),
    path("carriers_list/",views.carriers_list,name='carriers_list'),
    path("return_order/",views.return_order,name='return_order')
]
