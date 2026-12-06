from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, update_session_auth_hash
from django.contrib.auth.models import User
from django.db import models
from .models import Product, Sale,ShopInfo
from .forms import ProductForm, SaleForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import logout
import ollama


def dashboard(request):
    products = Product.objects.all()
    sales = Sale.objects.all()

    total_sales = sum(sale.total_amount for sale in sales)
    total_items_sold = sum(sale.quantity for sale in sales)

    low_stock_products = products.filter(
        stock_quantity__lte=models.F("minimum_stock")
    )
    notifications_enabled = request.session.get(
    "notifications_enabled", True
)

    context = {
        "products": products,
        "product_count": products.count(),
        "total_sales": total_sales,
        "total_items_sold": total_items_sold,
        "low_stock_products": low_stock_products,
        "notifications_enabled": notifications_enabled,
    }

    return render(request, "shop/dashboard.html", context)


def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = ProductForm()

    return render(
        request,
        "shop/add_product.html",
        {"form": form}
    )


def products(request):
    all_products = Product.objects.all()

    return render(
        request,
        "shop/products.html",
        {"all_products": all_products}
    )


def sales(request):
    if request.method == "POST":
        form = SaleForm(request.POST)

        if form.is_valid():
            sale = form.save(commit=False)

            product = sale.product
            quantity = sale.quantity

            if quantity <= product.stock_quantity:
                sale.total_amount = product.price * quantity
                sale.save()

                product.stock_quantity -= quantity
                product.save()

                return redirect("sales")
    else:
        form = SaleForm()

    return render(
        request,
        "shop/sales.html",
        {"form": form}
    )


def sales_history(request):
    all_sales = Sale.objects.all().order_by("-sale_date")

    return render(
        request,
        "shop/sales_history.html",
        {"all_sales": all_sales}
    )


def reports(request):
    sales = Sale.objects.all()

    total_revenue = sum(sale.total_amount for sale in sales)
    total_items_sold = sum(sale.quantity for sale in sales)

    context = {
        "total_revenue": total_revenue,
        "total_items_sold": total_items_sold,
        "sales": sales,
    }

    return render(
        request,
        "shop/reports.html",
        context
    )


def settings(request):
    notifications_enabled = request.session.get(
        "notifications_enabled", True
    )
    app_language = request.session.get("app_language", "en")
    ai_response_style = request.session.get(
        "ai_response_style", "simple"
    )

    if request.method == "POST":
        if "notifications_enabled" in request.POST:
            notifications_enabled = (
                request.POST.get("notifications_enabled") == "on"
            )
            request.session["notifications_enabled"] = notifications_enabled

        if "app_language" in request.POST:
            selected_language = request.POST.get("app_language")
            if selected_language in ["en", "hi"]:
                app_language = selected_language
                request.session["app_language"] = app_language

        if "ai_response_style" in request.POST:
            selected_style = request.POST.get("ai_response_style")
            if selected_style in ["simple", "friendly", "professional"]:
                ai_response_style = selected_style
                request.session["ai_response_style"] = ai_response_style

    return render(
        request,
        "shop/settings.html",
        {
            "notifications_enabled": notifications_enabled,
            "app_language": app_language,
            "ai_response_style": ai_response_style,
        },
    )

def account(request):
    if request.method == "POST":
        user = request.user

        user.username = request.POST.get("username", "").strip()
        user.email = request.POST.get("email", "").strip()

        user.save()

        return redirect("account")

    return render(request, "shop/account.html")
def change_password(request):

    error = ""

    if request.method == "POST":

        old_password = request.POST.get("old_password", "")
        new_password = request.POST.get("new_password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not request.user.is_authenticated:
            return redirect("create_account")

        if not request.user.check_password(old_password):
            error = "Current password is incorrect."

        elif new_password != confirm_password:
            error = "New passwords do not match."

        elif len(new_password) < 8:
            error = "New password must be at least 8 characters long."

        elif old_password == new_password:
            error = "New password must be different from your current password."

        else:
            request.user.set_password(new_password)
            request.user.save()

            update_session_auth_hash(request, request.user)

            return redirect("settings")

    return render(
        request,
        "shop/change_password.html",
        {"error": error}
    )
def inventory(request):
    products = Product.objects.all().order_by("stock_quantity")

    context = {
        "products": products,
    }

    return render(
        request,
        "shop/inventory.html",
        context
    )
def ai_assistant(request):
    answer = ""

    if request.method == "POST":
        question = request.POST.get("question", "").strip()

        products = Product.objects.all()
        sales = Sale.objects.all()

        total_revenue = sum(sale.total_amount for sale in sales)
        total_items_sold = sum(sale.quantity for sale in sales)

        low_stock = [
            product for product in products
            if product.stock_quantity <= product.minimum_stock
        ]

        best_selling = {}

        for sale in sales:
            name = sale.product.name
            best_selling[name] = best_selling.get(name, 0) + sale.quantity

        if best_selling:
            best_product = max(best_selling, key=best_selling.get)
            best_quantity = best_selling[best_product]
        else:
            best_product = "No sales yet"
            best_quantity = 0

        shop_summary = f"""
Products:
{', '.join(product.name for product in products) or 'No products'}

Total revenue:
₹{total_revenue}

Total items sold:
{total_items_sold}

Low stock products:
{', '.join(product.name for product in low_stock) or 'None'}

Best-selling product:
{best_product} ({best_quantity} items sold)
"""

        prompt = f"""
You are a small shop assistant.

Answer the shopkeeper's question using ONLY this information:

{shop_summary}

Question:
{question}

Give a short, direct answer.
Do not invent information.
"""

        response = ollama.chat(
            model="llama3.2:1b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        answer = response["message"]["content"]

    return render(
        request,
        "shop/ai_assistant.html",
        {"answer": answer}
    )
def create_account(request):

    error = ""

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not username:
            error = "Username is required."

        elif User.objects.filter(username=username).exists():
            error = "This username already exists."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif len(password) < 8:
            error = "Password must be at least 8 characters long."

        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            login(request, user)

            return redirect("settings")

    return render(
        request,
        "shop/create_account.html",
        {"error": error}
    )
def login_view(request):

    error = ""

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect("dashboard")

        else:

            error = "Incorrect username or password."

    return render(
        request,
        "shop/login.html",
        {"error": error}
    )
def forgot_password(request):

    message = ""

    if request.method == "POST":

        email = request.POST.get("email", "").strip()

        user_exists = User.objects.filter(
            email__iexact=email
        ).exists()

        if user_exists:
            message = (
                "If an account exists with that email, "
                "password recovery instructions will be sent."
            )
        else:
            message = (
                "If an account exists with that email, "
                "password recovery instructions will be sent."
            )

    return render(
        request,
        "shop/forgot_password.html",
        {"message": message}
    )
def shop_info(request):
    shop_info, created = ShopInfo.objects.get_or_create(
        id=1,
        defaults={"shop_name": "My Shop"}
    )

    business_types = [
        "Retail",
        "Grocery",
        "Clothing",
        "Electronics",
        "Pharmacy",
        "Food and Beverage",
    ]

    saved = False

    if request.method == "POST":
        shop_info.shop_name = request.POST.get("shop_name", "").strip()
        shop_info.owner_name = request.POST.get("owner_name", "").strip()
        shop_info.phone_number = request.POST.get("phone_number", "").strip()
        shop_info.address = request.POST.get("address", "").strip()
        shop_info.business_type = request.POST.get("business_type", "").strip()

        shop_info.save()
        saved = True

    return render(
        request,
        "shop/shop_info.html",
        {
            "shop_info": shop_info,
            "business_types": business_types,
            "saved": saved,
        }
    )
def currency_settings(request):
    currencies = [
        ("INR", "₹ INR - Indian Rupee"),
        ("USD", "$ USD - US Dollar"),
        ("EUR", "€ EUR - Euro"),
        ("GBP", "£ GBP - British Pound"),
        ("JPY", "¥ JPY - Japanese Yen"),
        ("AED", "د.إ AED - UAE Dirham"),
    ]

    selected_currency = request.session.get("currency", "INR")
    saved = False

    if request.method == "POST":
        currency = request.POST.get("currency", "INR")

        if currency in dict(currencies):
            request.session["currency"] = currency
            selected_currency = currency
            saved = True

    return render(
        request,
        "shop/currency_settings.html",
        {
            "currencies": currencies,
            "selected_currency": selected_currency,
            "saved": saved,
        }
    )
@login_required(login_url="/login/")
def delete_account(request):
    if request.method == "POST":
        user = request.user

        from django.contrib.auth import logout
        logout(request)
        user.delete()

        return redirect("login")

    return render(request, "shop/delete_account.html")