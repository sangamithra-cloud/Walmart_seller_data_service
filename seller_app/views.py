from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from seller_app.services.seller_api import get_access_token
from seller_app.services.data_fetch import fetch_orders,fetch_order_item,fetch_items,fetch_inventory,fetch_carriers, fetch_returns

from .models import Seller, Order, InventoryItem, Item, ReturnOrder, Carrier
from .serializers import SellerSerializer, OrderSerializer, ItemSerializer, InventoryItemSerializer,CarrierSerializer,ReturnOrderSerializer

import traceback


from django.http import JsonResponse

def home(request):
    return JsonResponse({"message": "Walmart Seller Data Service API"})


@api_view(['GET'])
def get_walmart_token_view(request):
   
    try:
        token = get_access_token()
        return Response({"access_token": token})
    except Exception as e:

       
        traceback.print_exc()
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




@api_view(['GET'])
def orders_list(request):
    orders = Order.objects.prefetch_related('items').all()
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def order_detail(request, purchase_order_id):
    try:
        order = Order.objects.prefetch_related('items').get(
            purchase_order_id=purchase_order_id
        )
        serializer = OrderSerializer(order)
        return Response(serializer.data)
    except Order.DoesNotExist:
        return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def items_list(request):
    items = Item.objects.all()
    serializer = ItemSerializer(items, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def inventory_list(request):
    inventory = InventoryItem.objects.all()
    serializer = InventoryItemSerializer(inventory, many=True)
    return Response(serializer.data)

     
@api_view(['GET'])
def carriers_list(request):
    carriers = Carrier.objects.all()
    serializer = CarrierSerializer(carriers, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def return_order(request):
    returns = ReturnOrder.objects.all()
    serializer = ReturnOrderSerializer(returns, many=True)
    return Response(serializer.data)

#sync-to update database


@api_view(['POST'])
def sync_orders(request):
    try:
        result = fetch_orders()
        return Response(
            {"message": "Orders synced", "result": result},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    


@api_view(['POST'])
def sync_order_detail(request, purchase_order_id):
    try:
        if not Order.objects.filter(purchase_order_id=purchase_order_id).exists():
            return Response(
                {"error": f"Order {purchase_order_id} not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        result = fetch_order_item(purchase_order_id)
        return Response(
            {
                "message": "Order item synced successfully",
                "purchase_order_id": purchase_order_id,
                "result": result
            },
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    

@api_view(['POST'])
def sync_items(request):
    try:
        result=fetch_items()
        return Response(
            {"message": "items synced", "result": result},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
@api_view(['POST'])
def sync_inventory(request):
    try:
        result=fetch_inventory()
        return Response(
            {"message": "inventory synced", "result": result},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    
@api_view(['POST'])
def sync_carriers(request):
    try:
        result=fetch_carriers()
        return Response(
            {"message": "carriers synced", "result": result},
            status=status.HTTP_200_OK
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
def sync_retuns(request):
    try:
        result=fetch_returns()
        return Response(
            {   "message":"returns synced","result":result},
                 status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {"error":str(e)},
            status=status.HTTP_500_INTERNAL_SERVER
        )
    
            
        