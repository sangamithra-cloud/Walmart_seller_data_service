import uuid
import requests
from decimal import Decimal
from datetime import datetime
import json
from django.utils import timezone
from seller_app.services.seller_api import get_access_token
from seller_app.models import  Order,OrderItem,Item,InventoryItem,Carrier,ReturnOrder
from django.utils.dateparse import parse_datetime
from django.conf import settings



BASE_URL=settings.BASE_URL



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
    try:
        
        if not BASE_URL:
            return {"error": "BASE_URL is not configured", "status_code": 500}

        url = f"{BASE_URL}/orders"

        
        headers = get_walmart_headers()
        if not headers:
            return {"error": "Invalid headers generated", "status_code": 500}

        response = requests.get(url, headers=headers, timeout=30)
        
        try:
            data = response.json()
        except ValueError:
            return {"error": "Invalid JSON response", "status_code": 500}


        orders_list = (
            data.get("list", {})
                .get("elements", {})
                .get("order", [])
        )


      
        if not orders_list:
            return {
                "message": "No orders found",
                "orders_count": 0,
                "status_code": 200
            }

        purchase_ids = []

        for order_json in orders_list:

            # Handle stringified JSON
            if isinstance(order_json, str):
                try:
                    order_json = json.loads(order_json)
                except json.JSONDecodeError:
                    continue


            if not isinstance(order_json, dict):
                continue

            purchase_order_id = order_json.get("purchaseOrderId")
            if not purchase_order_id:
                continue

            shipping_info = order_json.get("shippingInfo", {})
            if not isinstance(shipping_info, dict):
                shipping_info = {}

            postal_address = shipping_info.get("postalAddress", {})
            if not isinstance(postal_address, dict):
                postal_address = {}

           
            def to_aware_datetime(timestamp):
                if not isinstance(timestamp, (int, float)):
                    return None
                try:
                    return timezone.make_aware(
                        datetime.fromtimestamp(timestamp / 1000)
                    )
                except Exception:
                    return None

            order_date = to_aware_datetime(order_json.get("orderDate"))
            estimated_ship_date = to_aware_datetime(
                shipping_info.get("estimatedShipDate")
            )
            estimated_delivery_date = to_aware_datetime(
                shipping_info.get("estimatedDeliveryDate")
            )

           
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

            purchase_ids.append(purchase_order_id)

        return {
            "message": "Orders processed successfully",
            "orders_count": len(purchase_ids),
            "purchase_ids": purchase_ids,
            "status_code": 200
        }

    except Exception as e:

        return {
            "error": str(e),
            "status_code": 500
        }
        

    

def fetch_order_item(purchaseOrderId):
    try:
        if not BASE_URL:
            return {"error": "BASE_URL not configured"}

        if not purchaseOrderId:
            return {"error": "purchaseOrderId is required", "status_code": 400}
        
        url = f"{BASE_URL}/orders/{purchaseOrderId}"
        headers = get_walmart_headers()
        if not headers :
            return {"error": "Invalid headers"}

        response = requests.get(url, headers=headers)
        # print("RAW RESPONSE")
        # print(response.text)
        
        

        try:
            data = response.json()
        except ValueError:
           try:
              data = json.loads(response.text)
           except json.JSONDecodeError:
            #   print("Response is not valid JSON")
              return
           
        try:
             order = Order.objects.get(purchase_order_id=purchaseOrderId)
        except Order.DoesNotExist:
            #  print("Order not found in DB")
             return
        order_lines = data.get("orderLines", {}).get("orderLine", [])

        if isinstance(order_lines, dict):
                order_lines = [order_lines]

        if not isinstance(order_lines, list):
           return {
        "error": "Invalid orderLines structure",
        "status_code": 500
                           }

        if not order_lines:
             return {
        "message": "No order item found",
       
        "status_code": 200
                               }

        for line in order_lines:
            item = line.get("item", {})
            charges = line.get("charges")
            order_line_quantity = line.get("orderLineQuantity", {}).get("amount", 1)

            OrderItem.objects.update_or_create(
                order=order,
                line_number=line.get("lineNumber"),
                defaults={
                    "sku": item.get("sku"),
                    "product_name": item.get("productName"),
                    "condition": item.get("condition"),
                    "quantity": int(order_line_quantity),
                    "unit_of_measurement": line.get("orderLineQuantity", {}).get("unitOfMeasurement"),
                    "price": Decimal(charges["charge"][0]["chargeAmount"]["amount"]) if charges else None,
                    "refund": line.get("refund"),
                    "fulfillment": line.get("fulfillment"),
                    "order_line_statuses": line.get("orderLineStatuses"),
                    "charges": charges,
                    "raw_data": line
                }
            )

    except Exception as e:

        return {
            "error": str(e),
            "status_code": 500
        }
        

def fetch_items():
    try:
        if not BASE_URL:
            return {"error": "BASE_URL not configured"}
    
    
        url = f"{BASE_URL}/items"
        headers = get_walmart_headers()
        if not headers :
                return {"error": "Invalid headers"}
    
        response = requests.get(url, headers=headers)
    
        try:
            data = response.json()
        except ValueError:
            try:
                data = json.loads(response.text)
            except json.JSONDecodeError:
                # print("Response is not valid JSON")
                return
    
        items_list = data.get("ItemResponse", [])
        
        if isinstance(items_list, dict):
                    items_list = [items_list]
    
        if not isinstance(items_list, list):
               return {
            "error": "Invalid structure",
            "status_code": 500
                               }
    
        if not items_list:
                 return {
            "message": "No items found",
            "item_count": 0,
            "status_code": 200
                                   }
        
    
        for item_json in items_list:
            if isinstance(item_json, str):
                try:
                    item_json = json.loads(item_json)
                except json.JSONDecodeError:
                    continue
    
            sku = item_json.get("sku")
            if not sku:
                continue
    
            # Walmart price structure
            price_data = item_json.get("price", {})
            price_amount = price_data.get("amount")
            currency = price_data.get("currency")
    
            Item.objects.update_or_create(
                                 sku=sku,
                                defaults={
                "product_name": item_json.get("productName"),
                "condition": item_json.get("condition"),
                "availability": item_json.get("availability"),
                "wpid": item_json.get("wpid"),
                "upc": item_json.get("upc"),
                "gtin": item_json.get("gtin"),
                "product_type": item_json.get("productType"),
                "price": Decimal(str(price_amount)) if price_amount else None,
                "currency": currency,
                "published_status": item_json.get("publishedStatus"),
                "unpublished_reasons": item_json.get("unpublishedReasons"),
                "shelf": item_json.get("shelf"),
                "lifecycle_status": item_json.get("lifecycleStatus"),
                "raw_data": item_json,
                 }
               )

        # print(f"Fetched and stored {len(items_list)} items")
        return items_list
    
    except Exception as e:
        return {
            "error": str(e),
            "status_code": 500
        }


def fetch_inventory():

    try:  
          if not BASE_URL:
            return {"error": "BASE_URL not configured"}
          url = f"{BASE_URL}/wfs/inventory"
          headers = get_walmart_headers()
          if not headers :
                return {"error": "Invalid headers"}
      
          response = requests.get(url, headers=headers)
      
          try:
              data = response.json()
          except ValueError:
              try:
                  data = json.loads(response.text)
              except json.JSONDecodeError:
                #   print("Response is not valid JSON")
                  return
          inventory_list = data.get("payload", {}).get("inventory", [])
      
          if isinstance(inventory_list, dict):
                    inventory_list = [inventory_list]
    
          if not isinstance(inventory_list, list):
               return {
            "error": "Invalid structure",
            "status_code": 500
                               }
    
          if not inventory_list:
                 return {
            "message": "No data found",
            "status_code": 200}
      
          for inv_json in inventory_list:
      
              item_info = inv_json.get("itemInformation", {})
              inventory_data = inv_json.get("inventoryData", {})
      
              sku = item_info.get("sku")
              if not sku:
                  continue
      
              InventoryItem.objects.update_or_create(
                
                  sku=sku,
                  defaults={
                      "item_name": item_info.get("itemName"),
                      "brand": item_info.get("brand"),
                      "stock_status": inventory_data.get("stockStatus"),
                      "available_units": inventory_data.get("availableUnits", 0),
                      "reserved_units": inventory_data.get("reservedUnits", 0),
                      "inbound_units": inventory_data.get("inboundUnits", 0),
                      "raw_data": inv_json
                  }
              )
      
          
    except Exception as e:

        return {
            "error": str(e),
            "status_code": 500
        }

def fetch_carriers():
    try:  
        if not BASE_URL:
            return {"error": "BASE_URL not configured"}  
        url = f"{BASE_URL}/shipping/labels/carriers"
        headers = get_walmart_headers()
        if not headers :
                return {"error": "Invalid headers"}
        response = requests.get(url, headers=headers)
        # print("RAW RESPONSE")
        # print(response.text)
    
        try:
            data = response.json()
        except ValueError:
            try:
                data = json.loads(response.text)
            except json.JSONDecodeError:
                # print("Response is not valid JSON")
                return
        carriers_data = data.get("carriers", [])
        if isinstance(carriers_data, dict):
                   carriers_data = [carriers_data]
    
        if not isinstance(carriers_data, list):
               return {
            "error": "Invalid structure",
            "status_code": 500}
                               
    
        if not carriers_data:
                 return {
            "message": "No data found",
            "status_code": 200}
    
        for carrier_json in carriers_data:
            Carrier.objects.update_or_create(
                carrier_id=carrier_json.get("carrierId"),
                defaults={
                    "short_name": carrier_json.get("shortName"),
                    "carrier_name": carrier_json.get("carrierName"),
                    "is_byoa_enabled": carrier_json.get("isByoaEnabled", False),
                    "raw_data": carrier_json
                }
            )
         
    except Exception as e:
         return {
            "error": str(e),
            "status_code": 500
        }


def fetch_returns():
    try:
        if not BASE_URL:
            return {"error": "BASE_URL not configured"} 
        url = f"{BASE_URL}/returns"
        headers = get_walmart_headers()
        if not headers :
                return {"error": "Invalid headers"}
        response = requests.get(url, headers=headers)
        # print("RAW RESPONSE")
        # print(response.text)
    
        try:
            data = response.json()
        except ValueError:
            try:
                data = json.loads(response.text)
            except json.JSONDecodeError:
                # print("Response is not valid JSON")
                return
        returns_data = data.get("returnOrders", [])
        if isinstance(returns_data, dict):
                   returns_data= [returns_data]
    
        if not isinstance(returns_data, list):
               return {
            "error": "Invalid structure",
            "status_code": 500
                               }
    
        if not returns_data:
                 return {
            "message": "No data found",
            "status_code": 200}
        for return_json in returns_data:
    
            ReturnOrder.objects.update_or_create(
                return_order_id=return_json.get("returnOrderId"),
                defaults={
                    "customer_email": return_json.get("customerEmailId"),
                    "customer_first_name": return_json.get("customerName", {}).get("firstName"),
                    "customer_last_name": return_json.get("customerName", {}).get("lastName"),
                    "customer_order_id": return_json.get("customerOrderId"),
                    "return_order_date": parse_datetime(return_json.get("returnOrderDate")),
                    "return_by_date": parse_datetime(return_json.get("returnByDate")) if return_json.get("returnByDate") else None,
                    "refund_mode": return_json.get("refundMode"),
                    "total_refund_amount": return_json.get("totalRefundAmount", {}).get("currencyAmount"),
                    "currency": return_json.get("totalRefundAmount", {}).get("currencyUnit"),
                    "return_channel": return_json.get("returnChannel", {}).get("channelName"),
                    "raw_data": return_json  
                }
            )
    
    except Exception as e:
           return {
            "error": str(e),
            "status_code": 500
        }
    



