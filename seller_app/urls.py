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
    path("return_order/",views.return_order,name='return_order'),
    

    #sync endpoints
    path('sync/orders/', views.sync_orders, name='sync_orders'),
    path('sync/order-detail/<str:purchase_order_id>/', views.sync_order_detail, name='sync_order_items'),
    path('sync/items_list/',views.sync_items,name='sync_items'),
    path('sync/inventory_list/',views.sync_inventory,name='sync_inventory'),
    path('sync/carriers_list/',views.sync_carriers,name='sync_carriers'),
    path('sync/return_order/',views.sync_retuns,name='sync_retuns')
    
]
