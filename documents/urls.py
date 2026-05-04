from django.urls import path

from .views import (
    ConvertQuoteToInvoiceView,
    DocumentCreateView,
    DocumentDeleteView,
    DocumentDetailView,
    DocumentListView,
    DocumentUpdateView,
    NextDocumentNumberView,
    ProductCategoryCreateView,
    ProductCreateView,
    ProductDeleteView,
    ProductListView,
    ProductUpdateView,
)

urlpatterns = [
    path('next-number/', NextDocumentNumberView.as_view(), name='document-next-number'),
    path('products/', ProductListView.as_view(), name='product-list'),
    path('products/new/', ProductCreateView.as_view(), name='product-create'),
    path('products/categories/new/', ProductCategoryCreateView.as_view(), name='product-category-create'),
    path('products/<int:pk>/edit/', ProductUpdateView.as_view(), name='product-update'),
    path('products/<int:pk>/delete/', ProductDeleteView.as_view(), name='product-delete'),
    path('', DocumentListView.as_view(), name='document-list'),
    path('new/', DocumentCreateView.as_view(), name='document-create'),
    path('<int:pk>/', DocumentDetailView.as_view(), name='document-detail'),
    path('<int:pk>/edit/', DocumentUpdateView.as_view(), name='document-update'),
    path('<int:pk>/delete/', DocumentDeleteView.as_view(), name='document-delete'),
    path('<int:pk>/convert-to-invoice/', ConvertQuoteToInvoiceView.as_view(), name='document-convert-to-invoice'),
]
