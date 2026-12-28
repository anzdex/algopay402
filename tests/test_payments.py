import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from algopay402.payments import new_account, build_signed_payment, verify_payment, PRICE_MICROALGO

def test_valid_payment_verifies():
    sk, buyer = new_account(); _, seller = new_account()
    _, b64 = build_signed_payment(sk, buyer, seller)
    ok, reason, txid = verify_payment(b64, seller)
    assert ok and txid

def test_wrong_receiver_rejected():
    sk, buyer = new_account(); _, seller = new_account(); _, other = new_account()
    _, b64 = build_signed_payment(sk, buyer, seller)
    ok, reason, _ = verify_payment(b64, other)
    assert not ok and "receiver" in reason

def test_underpayment_rejected():
    sk, buyer = new_account(); _, seller = new_account()
    _, b64 = build_signed_payment(sk, buyer, seller, amount=PRICE_MICROALGO - 1)
    ok, reason, _ = verify_payment(b64, seller)
    assert not ok and "amount" in reason

def test_garbage_rejected():
    _, seller = new_account()
    ok, _, _ = verify_payment("aGVsbG8=", seller)
    assert not ok
