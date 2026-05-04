from django.contrib import admin

from .models import Document, DocumentItem, Product, ProductCategory


class DocumentItemInline(admin.TabularInline):
    model = DocumentItem
    extra = 1


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('number', 'document_type', 'client', 'status', 'total_amount', 'created_at')
    list_filter = ('document_type', 'status', 'vat_mode')
    search_fields = ('number', 'client__client_name', 'client__company_name', 'reference')
    inlines = [DocumentItemInline]


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    search_fields = ('name',)
    list_filter = ('is_active',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'product_type', 'unit_price', 'is_vatable', 'is_active')
    list_filter = ('category', 'product_type', 'is_vatable', 'is_active')
    search_fields = ('name', 'description')
