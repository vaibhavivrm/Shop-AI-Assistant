
from django import forms
from .models import Product, Sale


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product

        fields = [
            "name",
            "category",
            "price",
            "stock_quantity",
            "minimum_stock",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "Product name"
            }),

            "category": forms.TextInput(attrs={
                "placeholder": "Category"
            }),

            "price": forms.NumberInput(attrs={
                "placeholder": "Price"
            }),

            "stock_quantity": forms.NumberInput(attrs={
                "placeholder": "Stock quantity"
            }),

            "minimum_stock": forms.NumberInput(attrs={
                "placeholder": "Minimum stock"
            }),
        }


class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ["product", "quantity"]
