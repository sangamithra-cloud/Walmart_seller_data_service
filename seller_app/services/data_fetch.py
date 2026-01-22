import uuid
import requests
from datetime import datetime
import json
from django.utils import timezone
from seller_app.services.seller_api import get_access_token
from seller_app.models import Seller, Order
# OrderItem, Item, InventoryItem, ReturnOrder, ReturnOrderLine, Carrier
BASE_URL="https://marketplace.walmartapis.com/v3"


def get_walmart_headers():
   
    access_token = get_access_token()  

    headers = {
        "WM_SEC.ACCESS_TOKEN": access_token,
        "WM_QOS.CORRELATION_ID": str(uuid.uuid4()),  
        "Authorization": f"Bearer {access_token}",  
        "WM_SVC.NAME": "Walmart Marketplace",        
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    
    return headers



def fetch_orders():
    url = f"{BASE_URL}/orders"
    headers = get_walmart_headers()

    response = requests.get(url, headers=headers)
    print("RAW RESPONSE")
    print(response.text)

    # Parse JSON safely
    try:
        data = response.json()
    except ValueError:
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            print("Response is not valid JSON")
            return

    orders_list = data.get("list", {}).get("elements", {}).get("order", [])
    print("Orders received:", len(orders_list))

    for order_json in orders_list:
        # Some APIs return stringified JSON inside JSON; handle that
        if isinstance(order_json, str):
            try:
                order_json = json.loads(order_json)
            except json.JSONDecodeError:
                continue

        purchase_order_id = order_json.get("purchaseOrderId")
        if not purchase_order_id:
            continue

        shipping_info = order_json.get("shippingInfo", {})
        postal_address = shipping_info.get("postalAddress", {})

        # Convert timestamps to timezone-aware datetimes
        def to_aware_datetime(timestamp):
            if not timestamp:
                return None
            return timezone.make_aware(datetime.fromtimestamp(timestamp / 1000))

        order_date = to_aware_datetime(order_json.get("orderDate"))
        estimated_ship_date = to_aware_datetime(shipping_info.get("estimatedShipDate"))
        estimated_delivery_date = to_aware_datetime(shipping_info.get("estimatedDeliveryDate"))

        # Save or update order in DB
        Order.objects.update_or_create(
            purchase_order_id=purchase_order_id,
            defaults={
                "customer_order_id": order_json.get("customerOrderId"),
                "customer_email": order_json.get("customerEmailId"),
                "order_date": order_date,
                "shipping_method": shipping_info.get("methodCode"),
                "carrier_method_name": shipping_info.get("carrierMethodName"),
                "estimated_ship_date": estimated_ship_date,
                "estimated_delivery_date": estimated_delivery_date,
                "phone": shipping_info.get("phone"),
                "ship_name": postal_address.get("name"),
                "ship_address1": postal_address.get("address1"),
                "ship_address2": postal_address.get("address2"),
                "ship_city": postal_address.get("city"),
                "ship_state": postal_address.get("state"),
                "ship_postal_code": postal_address.get("postalCode"),
                "ship_country": postal_address.get("country"),
                "raw_data": order_json
            }
        )

    print(f"Fetched and stored {len(orders_list)} orders")

