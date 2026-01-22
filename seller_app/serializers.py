from rest_framework import serializers
from .models import Seller, Order, OrderItem, InventoryItem, Item,ReturnOrder, ReturnOrderLine, Carrier


class SellerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seller
        fields = '__all__'


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)  # nested items

    class Meta:
        model = Order
        fields = '__all__'



class InventoryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = '__all__'



class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = '__all__'




class ReturnOrderLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReturnOrderLine
        fields = '__all__'



class ReturnOrderSerializer(serializers.ModelSerializer):
    lines = ReturnOrderLineSerializer(many=True, read_only=True)  # nested lines

    class Meta:
        model = ReturnOrder
        fields = '__all__'



class CarrierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carrier
        fields = '__all__'
