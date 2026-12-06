"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from shop.views import add_product,dashboard, delete_account, login_view,products,sales,sales_history,reports,inventory,ai_assistant,settings,account,change_password,create_account,login_view,forgot_password,shop_info,currency_settings,delete_account
from django.contrib.auth.views import LogoutView





urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard, name="dashboard"),
    path("add-product/", add_product, name="add_product"),
    path("products/", products, name="products"),
    path("sales/", sales, name="sales"),
    path("sales-history/", sales_history, name="sales_history"),
    path("reports/", reports, name="reports"),
    path("inventory/",inventory,name="inventory"),
    path("ai-assistant/",ai_assistant,name="ai_assistant"),
    path("settings/",settings,name="settings"),
    path("currency-settings/",currency_settings,name="currency_settings"),
    path("account/",account,name="account"),
    path("change-password/",change_password,name="change_password"),
    path("create_account/",create_account,name="create_account"),
    path("login/",login_view,name="login"),
    path("forgot-password/",forgot_password,name="forgot_password"),
    path("shop-information/",shop_info,name="shop_info"),
    path("logout/", LogoutView.as_view(next_page="login"), name="logout"),
    path("delete-account/", delete_account, name="delete_account"),
]