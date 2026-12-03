
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Product
from django_otp import login as otp_login
from django_otp.plugins.otp_totp.models import TOTPDevice


class ProductModelTests(TestCase):

    def test_product_creation(self):
        product = Product.objects.create(
            name="Classic Burger",
            description="A classic beef burger",
            price=Decimal("5.99"),
            category="burgers",
            ingredients="Beef, lettuce, tomato, bun",
            stock=10,
            is_available=True,
        )

        self.assertEqual(product.name, "Classic Burger")
        self.assertEqual(product.price, Decimal("5.99"))
        self.assertEqual(product.category, "burgers")
        self.assertTrue(product.is_available)

    def test_product_string_representation(self):
        product = Product.objects.create(
            name="Classic Burger",
            price=Decimal("5.99"),
        )

        self.assertEqual(str(product), "Classic Burger")



class ProductAdminTests(TestCase):
    def setUp(self):
        User = get_user_model()

        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="testpassword123",
        )

        self.client.force_login(self.admin_user)

        device = TOTPDevice.objects.create(
            user=self.admin_user,
            name="Test device",
            confirmed=True,
        )

        session = self.client.session
        session["otp_device_id"] = device.persistent_id
        session.save()

    def test_admin_can_access_product_list(self):
        response = self.client.get(
            reverse("admin:products_product_changelist")
        )
        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_product_add_page(self):
        response = self.client.get(
            reverse("admin:products_product_add")
        )
        self.assertEqual(response.status_code, 200)


class InventoryReportTests(TestCase):
    def setUp(self):
        User = get_user_model()

        self.staff_user = User.objects.create_user(
            username="staffuser",
            password="TestPass123!",
            is_staff=True,
        )

        self.regular_user = User.objects.create_user(
            username="regularuser",
            password="TestPass123!",
            is_staff=False,
        )

        Product.objects.create(
            name="Classic Burger",
            price=5.99,
            stock=10,
        )

        Product.objects.create(
            name="Apple Pie",
            price=2.99,
            stock=4,
        )

        Product.objects.create(
            name="Cheeseburger",
            price=6.49,
            stock=0,
        )

        self.url = reverse("inventory-report")

    def test_staff_user_can_view_inventory_report(self):
        self.client.force_login(self.staff_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Wakedonalds Inventory Report")
        self.assertContains(response, "Classic Burger")
        self.assertContains(response, "Apple Pie")
        self.assertContains(response, "Cheeseburger")

    def test_inventory_statuses_display_correctly(self):
        self.client.force_login(self.staff_user)

        response = self.client.get(self.url)

        self.assertContains(response, "In Stock")
        self.assertContains(response, "Low Stock")
        self.assertContains(response, "Out of Stock")

    def test_regular_user_cannot_access_inventory_report(self):
        self.client.force_login(self.regular_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_anonymous_user_cannot_access_inventory_report(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)