"""Algorand payment construction + verification for x402 exact scheme."""
import base64
from algosdk import account, encoding, transaction
from algosdk.v2client import algod

TESTNET_ALGOD = "https://testnet-api.algonode.cloud"
PRICE_MICROALGO = 10_000  # 0.01 ALGO per API call

def client():
    return algod.AlgodClient("", TESTNET_ALGOD)

def new_account():
    """Throwaway TestNet account. Private key stays in caller memory/file."""
    sk, addr = account.generate_account()
    return sk, addr

def build_signed_payment(sender_sk, sender_addr, receiver_addr, amount=PRICE_MICROALGO, note=b"algopay402"):
    params = client().suggested_params()
    txn = transaction.PaymentTxn(sender_addr, params, receiver_addr, amount, note=note)
    signed = txn.sign(sender_sk)
    return signed, encoding.msgpack_encode(signed)

def decode_signed(b64):
    raw = base64.b64decode(b64)
    return encoding.msgpack_decode(base64.b64encode(raw).decode())

def verify_payment(b64_signed, receiver_addr, min_amount=PRICE_MICROALGO):
    """Verify a signed Algorand payment matches the x402 requirements.
    Returns (ok, reason, txid). Does not broadcast."""
    try:
        signed = decode_signed(b64_signed)
    except Exception as e:
        return False, f"undecodable payment: {e}", None
    txn = signed.transaction
    if not isinstance(txn, transaction.PaymentTxn):
        return False, "not a payment transaction", None
    if txn.receiver != receiver_addr:
        return False, "receiver mismatch", None
    if txn.amt < min_amount:
        return False, "amount below price", None
    if not signed.signature:
        return False, "unsigned", None
    return True, "ok", txn.get_txid()

def broadcast(b64_signed):
    """Broadcast to TestNet; requires the sender account to be funded."""
    raw = base64.b64decode(b64_signed)
    txid = client().send_raw_transaction(raw)
    confirmed = transaction.wait_for_confirmation(client(), txid, 4)
    return txid, confirmed.get("confirmed-round")
