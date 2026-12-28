"""Autonomous buyer agent: hits the API, gets 402, pays, retries."""
import base64, json, urllib.request, urllib.error
from .payments import build_signed_payment

def call_paid_api(base_url, sender_sk, sender_addr, path="/api/quote?pair=ALGO/USD"):
    url = base_url + path
    try:
        with urllib.request.urlopen(url) as r:
            return r.status, json.loads(r.read()), None
    except urllib.error.HTTPError as e:
        if e.code != 402:
            raise
        req = json.loads(e.read())
    accept = req["accepts"][0]
    print(f"[agent] 402 received: pay {accept['maxAmountRequired']} microAlgos "
          f"to {accept['payTo']} on {accept['network']}")
    signed, b64 = build_signed_payment(
        sender_sk, sender_addr, accept["payTo"], int(accept["maxAmountRequired"]))
    print(f"[agent] signed Algorand payment txid={signed.transaction.get_txid()}")
    request = urllib.request.Request(url, headers={"X-PAYMENT": b64})
    with urllib.request.urlopen(request) as r:
        return r.status, json.loads(r.read()), signed.transaction.get_txid()
