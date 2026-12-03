from django.utils.translation import gettext as _
from django.utils.translation import gettext_noop
from django.db import connection
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from products.models import Product


@api_view(['GET'])
def health_check(request):
    """
    Basic health-check endpoint for the Wakedonalds backend.
    """
    db_status = "unknown"

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

        db_status = "connected"

    except Exception as e:
        db_status = f"error: {e}"

    return Response({
        "status": "ok",
        "service": "wakedonalds-backend",
        "database": db_status,
    })


def menu_view(request):
    categories = {
        gettext_noop("Burgers"): [
            {
                "name": gettext_noop("Classic Burger"),
                "price": 5.99,
                "description": gettext_noop(
                    "Beef patty with lettuce, tomato, "
                    "pickles, and house sauce."
                ),
            },
            {
                "name": gettext_noop("Cheeseburger"),
                "price": 6.49,
                "description": gettext_noop(
                    "Beef patty with American cheese, "
                    "lettuce, tomato, and pickles."
                ),
            },
        ],

        gettext_noop("Sides"): [
            {
                "name": gettext_noop("French Fries"),
                "price": 2.49,
                "description": gettext_noop("Crispy golden fries."),
            },
            {
                "name": gettext_noop("Onion Rings"),
                "price": 3.49,
                "description": gettext_noop("Crispy battered onion rings."),
            },
        ],

        gettext_noop("Drinks"): [
            {
                "name": gettext_noop("Soft Drink"),
                "price": 1.99,
                "description": gettext_noop("Choice of fountain drink."),
            },
            {
                "name": gettext_noop("Iced Tea"),
                "price": 1.99,
                "description": gettext_noop("Freshly brewed iced tea."),
            },
        ],

        gettext_noop("Desserts"): [
            {
                "name": gettext_noop("Apple Pie"),
                "price": 2.99,
                "description": gettext_noop("Warm apple pie."),
            },
        ],
    }

    # Get the current products and their stock quantities
    # from the database. Match on the English name (the database
    # value), then translate only for display, so the menu still
    # finds its products when a customer switches language.
    products = {
        product.name: product
        for product in Product.objects.all()
    }

    translated = {}
    for category, items in categories.items():
        translated_items = []
        for item in items:
            product = products.get(item["name"])
            translated_items.append({
                "name": _(item["name"]),
                "description": _(item["description"]),
                # The database price wins so admin price changes show up.
                "price": product.price if product else item["price"],
                "product_id": product.id if product else None,
                "stock": product.stock if product else 0,
                "available": bool(product) and product.stock > 0,
            })
        translated[_(category)] = translated_items
    categories = translated

    return render(
        request,
        "menu.html",
        {
            "categories": categories,
        },
    )