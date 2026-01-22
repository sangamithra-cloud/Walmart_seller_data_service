from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from seller_app.services.seller_api import get_access_token
from .models import Seller, Order, InventoryItem, Item, ReturnOrder, Carrier
from .serializers import SellerSerializer, OrderSerializer
# InventoryItemSerializer,
#     ItemSerializer, ReturnOrderSerializer, CarrierSerializer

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

        print("Exception : ",e)
        traceback.print_exc()
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['GET'])
def sellers_list(request):
    sellers = Seller.objects.all()
    serializer = SellerSerializer(sellers, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def orders_list(request):
    orders = Order.objects.prefetch_related('items').all()
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


# @api_view(['GET'])
# def order_detail(request, pk):
#     try:
#         order = Order.objects.prefetch_related('items').get(pk=pk)
#         serializer = OrderSerializer(order)
#         return Response(serializer.data)
#     except Order.DoesNotExist:
#         return Response({"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND)


# @api_view(['GET'])
# def inventory_list(request):
#     inventory = InventoryItem.objects.all()
#     serializer = InventoryItemSerializer(inventory, many=True)
#     return Response(serializer.data)


# @api_view(['GET'])
# def items_list(request):
#     items = Item.objects.all()
#     serializer = ItemSerializer(items, many=True)
#     return Response(serializer.data)


# @api_view(['GET'])
# def return_orders_list(request):
#     returns = ReturnOrder.objects.prefetch_related('lines').all()
#     serializer = ReturnOrderSerializer(returns, many=True)
#     return Response(serializer.data)


# @api_view(['GET'])
# def carriers_list(request):
#     carriers = Carrier.objects.all()
#     serializer = CarrierSerializer(carriers, many=True)
#     return Response(serializer.data)
