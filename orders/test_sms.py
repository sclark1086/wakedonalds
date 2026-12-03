"""Tests for the 'order ready' text message (3.4)."""

from decimal import Decimal
from unittest import mock

from django.test import TestCase

from .models import Order
from .views import send_ready_sms

TWILIO_ENV = {
    "SMS_ENABLED": "True",
    "TWILIO_ACCOUNT_SID": "ACtest",
    "TWILIO_AUTH_TOKEN": "token",
    "TWILIO_FROM_NUMBER": "+19195550000",
}


class ReadySmsTests(TestCase):

    def make_order(self, **kwargs):
        fields = {
            "fulfillment_type": Order.FulfillmentType.PICKUP,
            "status": Order.Status.READY_FOR_PICKUP,
            "contact_phone": "9195551234",
            "subtotal": Decimal("10.00"),
            "tax": Decimal("0.73"),
            "total_price": Decimal("10.73"),
        }
        fields.update(kwargs)
        return Order.objects.create(**fields)

    @mock.patch.dict("os.environ", TWILIO_ENV)
    @mock.patch("orders.views.Client")
    def test_text_sent_when_pickup_order_ready(self, client_cls):
        order = self.make_order()
        client_cls.reset_mock()

        self.assertEqual(send_ready_sms(order), "submitted")

        sent = client_cls.return_value.messages.create.call_args.kwargs
        self.assertEqual(sent["to"], "+19195551234")
        self.assertIn(order.tracking_code, sent["body"])
        self.assertIn("ready for pickup", sent["body"])

    @mock.patch.dict("os.environ", TWILIO_ENV)
    @mock.patch("orders.views.Client")
    def test_status_change_to_ready_sends_text(self, client_cls):
        order = self.make_order(status=Order.Status.IN_PROGRESS)
        client_cls.reset_mock()

        order.status = Order.Status.READY_FOR_PICKUP
        # The status signal fires after the database commit.
        with self.captureOnCommitCallbacks(execute=True):
            order.save()

        client_cls.return_value.messages.create.assert_called_once()

    @mock.patch.dict("os.environ", {"SMS_ENABLED": "False"})
    @mock.patch("orders.views.Client")
    def test_no_text_when_sms_disabled(self, client_cls):
        self.assertEqual(send_ready_sms(self.make_order()), "disabled")
        client_cls.assert_not_called()

    @mock.patch.dict("os.environ", TWILIO_ENV)
    @mock.patch("orders.views.Client")
    def test_no_text_for_delivery_orders(self, client_cls):
        order = self.make_order(
            fulfillment_type=Order.FulfillmentType.DELIVERY,
            status=Order.Status.OUT_FOR_DELIVERY,
        )
        self.assertEqual(send_ready_sms(order), "not_applicable")

    @mock.patch.dict("os.environ", TWILIO_ENV)
    @mock.patch("orders.views.Client")
    def test_twilio_error_does_not_crash(self, client_cls):
        client_cls.return_value.messages.create.side_effect = Exception("down")
        with self.assertLogs("orders.views", level="ERROR"):
            self.assertEqual(send_ready_sms(self.make_order()), "failed")
