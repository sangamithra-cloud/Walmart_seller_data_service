from django.db import models

#seller details
class Seller(models.Model):
    name = models.CharField(max_length=255)
    seller_id = models.CharField(max_length=100, unique=True)
    marketplace = models.CharField(max_length=50, default="Walmart")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

#order
class Order(models.Model):
    # seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name="orders")

    purchase_order_id = models.CharField(max_length=50, unique=True)
    customer_order_id = models.CharField(max_length=50, null=True, blank=True)
    customer_email = models.EmailField(null=True, blank=True)
    order_date = models.DateTimeField(null=True, blank=True)

    # Shipping info
    shipping_method = models.CharField(max_length=50, null=True, blank=True)
    carrier_method_name = models.CharField(max_length=50, null=True, blank=True)
    estimated_ship_date = models.DateTimeField(null=True, blank=True)
    estimated_delivery_date = models.DateTimeField(null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)

    # Shipping address
    ship_name = models.CharField(max_length=255, null=True, blank=True)
    ship_address1 = models.CharField(max_length=255, null=True, blank=True)
    ship_address2 = models.CharField(max_length=255, null=True, blank=True)
    ship_city = models.CharField(max_length=100, null=True, blank=True)
    ship_state = models.CharField(max_length=50, null=True, blank=True)
    ship_postal_code = models.CharField(max_length=20, null=True, blank=True)
    ship_country = models.CharField(max_length=50, null=True, blank=True)
    ship_address_type = models.CharField(max_length=50, null=True, blank=True)

    # Ship node info
    ship_node_type = models.CharField(max_length=50, null=True, blank=True)
    ship_node_name = models.CharField(max_length=255, null=True, blank=True)
    ship_node_id = models.CharField(max_length=50, null=True, blank=True)

    raw_data = models.JSONField(null=True, blank=True)  
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.purchase_order_id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    
    line_number = models.CharField(max_length=10)
    sku = models.CharField(max_length=100)
    product_name = models.CharField(max_length=255)
    condition = models.CharField(max_length=50, null=True, blank=True)
    quantity = models.IntegerField(default=1)
    unit_of_measurement = models.CharField(max_length=50, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
   
    refund = models.JSONField(null=True, blank=True)
    fulfillment = models.JSONField(null=True, blank=True)
    order_line_statuses = models.JSONField(null=True, blank=True)
    charges = models.JSONField(null=True, blank=True)
    raw_data = models.JSONField(null=True, blank=True)  # full item JSON

    def __str__(self):
        return f"{self.sku} x {self.quantity} ({self.order.purchase_order_id})"

#Inventory
class InventoryItem(models.Model):
    seller = models.ForeignKey('Seller', on_delete=models.CASCADE)
    sku = models.CharField(max_length=100)
    item_name = models.CharField(max_length=255)
    brand = models.CharField(max_length=100, null=True, blank=True)
    stock_status = models.CharField(max_length=50)
    available_units = models.IntegerField(default=0)
    reserved_units = models.IntegerField(default=0)
    inbound_units = models.IntegerField(default=0)
    raw_data = models.JSONField(null=True, blank=True) 

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



class Item(models.Model):
    seller = models.ForeignKey('Seller', on_delete=models.CASCADE, related_name="items")
    
    sku = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=255)
    condition = models.CharField(max_length=50, null=True, blank=True)
    availability = models.CharField(max_length=50, null=True, blank=True)
    wpid = models.CharField(max_length=50, null=True, blank=True)
    upc = models.CharField(max_length=50, null=True, blank=True)
    gtin = models.CharField(max_length=50, null=True, blank=True)
    product_type = models.CharField(max_length=100, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=10, null=True, blank=True)
    published_status = models.CharField(max_length=50, null=True, blank=True)
    unpublished_reasons = models.JSONField(null=True, blank=True)
    shelf = models.JSONField(null=True, blank=True)
    lifecycle_status = models.CharField(max_length=50, null=True, blank=True)
    is_duplicate = models.BooleanField(default=False)
    
    raw_data = models.JSONField(null=True, blank=True)                                              
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.sku} - {self.product_name}"

#RETURN 
class ReturnOrder(models.Model):
    seller = models.ForeignKey('Seller', on_delete=models.CASCADE, related_name='return_orders')
    
    return_order_id = models.CharField(max_length=50, unique=True)
    customer_email = models.EmailField(null=True, blank=True)
    customer_first_name = models.CharField(max_length=100, null=True, blank=True)
    customer_last_name = models.CharField(max_length=100, null=True, blank=True)
    customer_order_id = models.CharField(max_length=50, null=True, blank=True)
    
    return_order_date = models.DateTimeField(null=True, blank=True)
    return_by_date = models.DateTimeField(null=True, blank=True)
    refund_mode = models.CharField(max_length=50, null=True, blank=True)
    total_refund_amount = models.DecimalField(max_digits=10, decimal_places=10, null=True, blank=True)
    currency = models.CharField(max_length=10, null=True, blank=True)
    
    return_channel = models.CharField(max_length=50, null=True, blank=True)
    raw_data = models.JSONField(null=True, blank=True)  # store full JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Return {self.return_order_id}"

#RETURN ORDER LINE
class ReturnOrderLine(models.Model):
    return_order = models.ForeignKey(ReturnOrder, on_delete=models.CASCADE, related_name='lines')
    
    return_order_line_number = models.CharField(max_length=10)
    sales_order_line_number = models.CharField(max_length=10, null=True, blank=True)
    return_reason = models.CharField(max_length=255, null=True, blank=True)
    return_description = models.TextField(null=True, blank=True)
    
    purchase_order_id = models.CharField(max_length=50, null=True, blank=True)
    purchase_order_line_number = models.CharField(max_length=10, null=True, blank=True)
    
    sku = models.CharField(max_length=100, null=True, blank=True)
    product_name = models.CharField(max_length=255, null=True, blank=True)
    condition = models.CharField(max_length=50, null=True, blank=True)
    item_weight = models.JSONField(null=True, blank=True)
    
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=10, null=True, blank=True)
    
    quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    quantity_unit = models.CharField(max_length=10, null=True, blank=True)
    refunded_quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    status = models.CharField(max_length=50, null=True, blank=True)
    current_delivery_status = models.CharField(max_length=50, null=True, blank=True)
    current_refund_status = models.CharField(max_length=50, null=True, blank=True)
    
    charges = models.JSONField(null=True, blank=True)
    refund_tracking_detail = models.JSONField(null=True, blank=True)
    item_return_settings = models.JSONField(null=True, blank=True)
    charge_totals = models.JSONField(null=True, blank=True)
    refund_channels = models.JSONField(null=True, blank=True)
    
    raw_data = models.JSONField(null=True, blank=True)  # store full JSON for reference
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.sku} (Return {self.return_order.return_order_id})"

#SHIPPING
class Carrier(models.Model):
    carrier_id = models.CharField(max_length=50, unique=True)
    short_name = models.CharField(max_length=255)
    carrier_name = models.CharField(max_length=255)
    is_byoa_enabled = models.BooleanField(default=False)
    raw_data = models.JSONField(null=True, blank=True)  # optional, store full JSON

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.carrier_name} ({self.carrier_id})"
