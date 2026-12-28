# AlgoPay402

x402-style **pay-per-call API on Algorand TestNet**, built for the
AlgoBharat Regional Hackathons Agentic Payments (x402) track.

An autonomous agent calls a paid API endpoint, receives HTTP 402 with
x402 payment requirements, signs a real Algorand payment transaction
(0.01 ALGO), retries with an `X-PAYMENT` header, and gets the data.
The server verifies receiver, amount, and signature, and rejects
replayed payment txids.

## Run the demo (free, no API key)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python demo/run_demo.py
```

The demo creates throwaway TestNet accounts, reads live suggested
params from the public TestNet node (`testnet-api.algonode.cloud`),
and runs the full 402 -> signed payment -> 200 flow locally.

## Run the server

```bash
ALGOPAY402_PAY_TO=<your testnet address> .venv/bin/python -m algopay402.server
curl -i http://127.0.0.1:8402/api/quote?pair=ALGO/USD   # -> 402
```

## Honest status

- Settlement in the demo is **verify mode**: the signed payment is
  fully constructed and verified, but not broadcast, because the
  throwaway buyer account is unfunded. Algorand's TestNet faucet is
  now login-gated (Lora Fund page, email code / dispenser token), so
  funding is a human step.
- Set `ALGOPAY402_SETTLE=broadcast` with a funded buyer and the same
  code broadcasts the payment and waits for on-chain confirmation
  (`algopay402/payments.py:broadcast`).
- The paid payload is live Algorand TestNet status (last round);
  swap in any data source behind the same paywall.
- Tests: `pytest` 4 passed (valid payment, wrong receiver,
  underpayment, garbage payment).

No mainnet funds, no paid APIs, no user wallet involved.
