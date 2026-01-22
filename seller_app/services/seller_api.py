
import os
import uuid
import requests
from requests.auth import HTTPBasicAuth
from django.conf import settings
from datetime import datetime, timedelta

client_id = settings.WALMART_CLIENT_ID
client_secret = settings.WALMART_CLIENT_SECRET
TOKEN_URL = "https://marketplace.walmartapis.com/v3/token"


_token_cache = {
    "access_token": None,
    "expires_at": None
}


def get_access_token():
    global _token_cache

    if _token_cache["access_token"] and _token_cache["expires_at"] > datetime.utcnow():
        return _token_cache["access_token"]
    
    data = {"grant_type": "client_credentials"}

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "WM_SVC.NAME": "Walmart Marketplace"
    }

    
    response = requests.post(
        TOKEN_URL,
        auth=HTTPBasicAuth(client_id, client_secret),
        headers=headers,
        data=data
    )
    response.raise_for_status()
    data = response.json()

    access_token = data["access_token"]
    expires_in = int(data.get("expires_in", 900)) 
    expires_at = datetime.utcnow() + timedelta(seconds=expires_in - 30)  
   
    _token_cache["access_token"] = access_token
    _token_cache["expires_at"] = expires_at

    return response.json()["access_token"]





