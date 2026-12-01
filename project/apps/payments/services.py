import razorpay
from django.conf import settings


def get_razorpay_client() -> razorpay.Client:
    """Return an authenticated Razorpay SDK client."""
    return razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )


def create_razorpay_order(order) -> dict:
    """Create a Razorpay order on Razorpay's servers (amount in paise)."""
    client = get_razorpay_client()
    amount_paise = int(order.total_amount * 100)
    return client.order.create(
        {
            "amount": amount_paise,
            "currency": "INR",
            "receipt": order.order_number,
            "payment_capture": 1,
        }
    )


def verify_razorpay_signature(
    razorpay_order_id: str, razorpay_payment_id: str, razorpay_signature: str
) -> None:
    """Verify Razorpay payment signature; raises SignatureVerificationError on mismatch."""
    client = get_razorpay_client()
    client.utility.verify_payment_signature(
        {
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature,
        }
    )


def verify_razorpay_webhook_signature(body: str, signature: str) -> None:
    """Verify Razorpay webhook X-Razorpay-Signature header."""
    client = get_razorpay_client()
    client.utility.verify_webhook_signature(
        body, signature, settings.RAZORPAY_WEBHOOK_SECRET
    )
