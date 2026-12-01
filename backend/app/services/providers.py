"""Live provider adapters. Missing credentials fail closed; no simulated payments."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from .personalization import RuleError


def configured(prefix, keys):
    return all(os.getenv(prefix + k) for k in keys)


def capabilities():
    return {"phonepe": configured("PHONEPE_", ("CLIENT_ID", "CLIENT_SECRET", "CLIENT_VERSION")), "phonepe_environment": os.getenv("PHONEPE_ENV", "sandbox"), "shiprocket": configured("SHIPROCKET_", ("EMAIL", "PASSWORD", "PICKUP_LOCATION"))}


def http(url, method="GET", body=None, headers=None, form=False):
    data = None
    headers = dict(headers or {})
    if body is not None:
        data = urllib.parse.urlencode(body).encode() if form else json.dumps(body).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded" if form else "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method=method), timeout=8) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError, ValueError):
        # Provider errors can contain credentials or buyer data: never echo them.
        raise RuleError("PROVIDER_UNAVAILABLE", "The provider could not complete this request. Verify status before retrying.", 502) from None


class PhonePe:
    def __init__(self):
        if not capabilities()["phonepe"]:
            raise RuleError("PHONEPE_NOT_CONFIGURED", "PhonePe credentials are not configured.", 503)
        production = os.getenv("PHONEPE_ENV", "sandbox") == "production"
        self.environment = "production" if production else "sandbox"
        self.base = "https://api.phonepe.com/apis/pg" if production else "https://api-preprod.phonepe.com/apis/pg-sandbox"
        self.auth = "https://api.phonepe.com/apis/identity-manager/v1/oauth/token" if production else self.base + "/v1/oauth/token"

    def headers(self):
        auth = http(self.auth, "POST", {"client_id": os.environ["PHONEPE_CLIENT_ID"], "client_secret": os.environ["PHONEPE_CLIENT_SECRET"], "client_version": os.environ["PHONEPE_CLIENT_VERSION"], "grant_type": "client_credentials"}, form=True)
        if not auth.get("access_token"):
            raise RuleError("PROVIDER_AUTH_FAILED", "Payment-provider authentication failed.", 502)
        return {"Authorization": "O-Bearer " + auth["access_token"]}

    def create(self, order):
        return http(self.base + "/checkout/v2/pay", "POST", {"merchantOrderId": order["id"], "amount": order["total_minor"], "expireAfter": 1200, "paymentFlow": {"type": "PG_CHECKOUT", "merchantUrls": {"redirectUrl": os.getenv("APP_ORIGIN", "http://localhost:3001") + "/orders?order=" + urllib.parse.quote(order["id"])}}}, self.headers())

    def status(self, order_id):
        return http(self.base + "/checkout/v2/order/" + urllib.parse.quote(order_id, safe="") + "/status", headers=self.headers())


class Shiprocket:
    base = "https://apiv2.shiprocket.in/v1/external"

    def __init__(self):
        if not capabilities()["shiprocket"]:
            raise RuleError("SHIPROCKET_NOT_CONFIGURED", "Shiprocket credentials and pickup location are not configured.", 503)

    def headers(self):
        auth = http(self.base + "/auth/login", "POST", {"email": os.environ["SHIPROCKET_EMAIL"], "password": os.environ["SHIPROCKET_PASSWORD"]})
        if not auth.get("token"):
            raise RuleError("PROVIDER_AUTH_FAILED", "Shipping-provider authentication failed.", 502)
        return {"Authorization": "Bearer " + auth["token"]}

    def create(self, order, parcel):
        buyer = order["buyer"]
        names = buyer["name"].split(" ", 1)
        body = {"order_id": order["id"], "order_date": time.strftime("%Y-%m-%d %H:%M", time.gmtime(order["created_at"])), "pickup_location": os.environ["SHIPROCKET_PICKUP_LOCATION"], "billing_customer_name": names[0], "billing_last_name": names[1] if len(names) > 1 else "", "billing_address": buyer["address"], "billing_city": buyer["city"], "billing_pincode": buyer["pincode"], "billing_state": buyer["state"], "billing_country": "India", "billing_email": buyer["email"], "billing_phone": buyer["phone"], "shipping_is_billing": True, "order_items": [{"name": order["title"], "sku": order["book_id"], "units": 1, "selling_price": order["subtotal_minor"] / 100}], "payment_method": "Prepaid", "sub_total": order["subtotal_minor"] / 100, "shipping_charges": order["shipping_minor"] / 100, **parcel}
        return http(self.base + "/orders/create/adhoc", "POST", body, self.headers())

    def track(self, shipment_id):
        return http(self.base + "/courier/track/shipment/" + urllib.parse.quote(str(shipment_id), safe=""), headers=self.headers())
