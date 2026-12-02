from django.test import SimpleTestCase, override_settings
from django.core import mail

from core.email_service import send_order_confirmation


class OrderConfirmationEmailTests(SimpleTestCase):

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"
    )
    def test_order_confirmation_email(self):

        result = send_order_confirmation(
            customer_email="test@example.com",
            order_number="WD1001",
            items=[
                {
                    "name": "Classic Burger",
                    "quantity": 2,
                    "price": 5.99
                },
                {
                    "name": "French Fries",
                    "quantity": 1,
                    "price": 2.49
                }
            ],
            total_price=14.47
        )

        self.assertEqual(result, 1)
        self.assertEqual(len(mail.outbox), 1)

        email = mail.outbox[0]

        self.assertIn("WD1001", email.subject)
        self.assertEqual(email.to, ["test@example.com"])
        self.assertIn("Classic Burger x2", email.body)
        self.assertIn("French Fries x1", email.body)
        self.assertIn("$14.47", email.body)

from django.test import TestCase
from django.urls import reverse

from products.models import Product


class MenuAvailabilityTests(TestCase):

    def test_menu_shows_available_and_out_of_stock_items(self):
        Product.objects.create(
            name="Classic Burger",
            price=5.99,
            stock=10
        )

        Product.objects.create(
            name="Cheeseburger",
            price=6.49,
            stock=0
        )

        response = self.client.get(reverse("menu"))

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Classic Burger"
        )

        self.assertContains(
            response,
            "Available"
        )

        self.assertContains(
            response,
            "Stock: 10"
        )

        self.assertContains(
            response,
            "Cheeseburger"
        )

        self.assertContains(
            response,
            "Out of Stock"
        )

class MenuTranslationTests(TestCase):
    """Switching language must not mark every item out of stock."""

    def test_spanish_menu_still_finds_products(self):
        Product.objects.create(name="Classic Burger", price=5.99, stock=10)

        self.client.post(reverse("set_language"), {"language": "es", "next": "/menu/"})
        response = self.client.get(reverse("menu"))

        self.assertContains(response, "Hamburguesa clásica")
        # Only the 6 items with no product in the database are sold out.
        self.assertEqual(response.content.decode().count('class="sold-out"'), 6)

    def test_menu_uses_database_price(self):
        Product.objects.create(name="Classic Burger", price="7.25", stock=3)

        response = self.client.get(reverse("menu"))

        self.assertContains(response, "$7.25")
        self.assertNotContains(response, "$5.99")


class HomeRedirectTests(TestCase):

    def test_root_redirects_to_menu(self):
        response = self.client.get("/")

        self.assertRedirects(response, reverse("menu"))
