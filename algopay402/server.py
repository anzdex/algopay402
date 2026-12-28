"""x402 pay-per-call API server (stdlib only).

GET /api/quote?pair=ALGO/USD
  -> 402 + payment requirements (x402 exact scheme, Algorand TestNet)
  -> with X-PAYMENT: base64 signed Algorand payment txn -> 200 + data
Replay protection: each payment txid can be spent once.
"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from .payments import PRICE_MICROALGO, verify_payment, broadcast, client

PAY_TO = os.environ.get("ALGOPAY402_PAY_TO", "")
SETTLE = os.environ.get("ALGOPAY402_SETTLE", "verify")  # verify | broadcast
_spent = set()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, code, obj):
        body = json.dumps(obj, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path != "/api/quote":
            return self._json(404, {"error": "not found"})
        pair = parse_qs(u.query).get("pair", ["ALGO/USD"])[0]
        payment = self.headers.get("X-PAYMENT")
        if not payment:
            return self._json(402, {
                "x402Version": 1,
                "error": "payment required",
                "accepts": [{
                    "scheme": "exact",
                    "network": "algorand-testnet",
                    "maxAmountRequired": str(PRICE_MICROALGO),
                    "asset": "ALGO (microAlgos)",
                    "payTo": PAY_TO,
                    "resource": "/api/quote",
                    "description": f"One quote call for {pair}",
                }],
            })
        ok, reason, txid = verify_payment(payment, PAY_TO)
        if not ok:
            return self._json(402, {"error": f"invalid payment: {reason}"})
        if txid in _spent:
            return self._json(402, {"error": "payment already spent (replay)"})
        settled = {"mode": SETTLE, "txid": txid}
        if SETTLE == "broadcast":
            try:
                txid2, rnd = broadcast(payment)
                settled.update({"txid": txid2, "confirmedRound": rnd})
            except Exception as e:
                return self._json(402, {"error": f"settlement failed: {e}"})
        _spent.add(txid)
        return self._json(200, {
            "pair": pair,
            "data": {"algorandTestnetLastRound": client().status()["last-round"]},
            "payment": settled,
        })

def main():
    if not PAY_TO:
        raise SystemExit("set ALGOPAY402_PAY_TO to the receiving TestNet address")
    port = int(os.environ.get("PORT", "8402"))
    print(f"AlgoPay402 listening on :{port} payTo={PAY_TO} settle={SETTLE}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()

if __name__ == "__main__":
    main()
