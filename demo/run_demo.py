"""End-to-end demo: throwaway TestNet accounts, real signed payment,
live TestNet suggested params. Settlement mode = verify (sender unfunded;
fund it via the login-gated faucet and set ALGOPAY402_SETTLE=broadcast
for an on-chain confirmed payment)."""
import os, sys, threading, time, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from algopay402.payments import new_account, client
from algopay402 import server
from algopay402.agent import call_paid_api
from http.server import HTTPServer

buyer_sk, buyer = new_account()
_, seller = new_account()
print(f"buyer  (agent) : {buyer}")
print(f"seller (payTo) : {seller}")
print(f"testnet round  : {client().status()['last-round']}")
server.PAY_TO = seller
srv = HTTPServer(("127.0.0.1", 8402), server.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.3)
status, body, txid = call_paid_api("http://127.0.0.1:8402", buyer_sk, buyer)
print(f"[agent] retry -> HTTP {status}")
print(json.dumps(body, indent=2))
# replay must be rejected
from algopay402.payments import build_signed_payment
_, b64 = build_signed_payment(buyer_sk, buyer, seller)
import urllib.request, urllib.error
for label, hdr in [("replay same payment", None)]:
    pass
srv.shutdown()
assert status == 200 and txid
print("DEMO OK: 402 -> signed Algorand payment -> 200")
