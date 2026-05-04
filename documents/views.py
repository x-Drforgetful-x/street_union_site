from django.contrib import messages
from core.mixins import StaffRequiredMixin
from django.db.models import Q
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import DocumentForm, DocumentItemFormSet, ProductCategoryForm, ProductForm
from .models import Document, DocumentItem, Product, ProductCategory


class DocumentListView(StaffRequiredMixin, ListView):
    model = Document
    template_name = 'documents/document_list.html'
    context_object_name = 'documents'
    paginate_by = 20

    def get_queryset(self):
        queryset = Document.objects.select_related('client').order_by('-created_at')
        selected_type = self.request.GET.get('type')
        selected_status = self.request.GET.get('status')
        query = self.request.GET.get('q')

        if selected_type in {choice[0] for choice in Document.DocumentType.choices}:
            queryset = queryset.filter(document_type=selected_type)
        if selected_status in {choice[0] for choice in Document.Status.choices}:
            queryset = queryset.filter(status=selected_status)
        if query:
            queryset = queryset.filter(
                Q(number__icontains=query)
                | Q(client__client_name__icontains=query)
                | Q(client__company_name__icontains=query)
                | Q(reference__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['selected_type'] = self.request.GET.get('type', '')
        context['selected_status'] = self.request.GET.get('status', '')
        context['search_query'] = self.request.GET.get('q', '')
        context['type_choices'] = Document.DocumentType.choices
        context['status_choices'] = Document.Status.choices
        return context


class DocumentDetailView(StaffRequiredMixin, DetailView):
    model = Document
    template_name = 'documents/document_detail.html'
    context_object_name = 'document'


class DocumentCreateView(StaffRequiredMixin, CreateView):
    model = Document
    form_class = DocumentForm
    template_name = 'documents/document_form.html'
    success_url = reverse_lazy('document-list')

    def get_initial(self):
        initial = super().get_initial()
        selected_type = self.request.GET.get('type')
        if selected_type in {choice[0] for choice in Document.DocumentType.choices}:
            initial['document_type'] = selected_type
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = DocumentItemFormSet(self.request.POST)
        else:
            context['formset'] = DocumentItemFormSet()
        context['title'] = 'Create Document'
        products = Product.objects.filter(is_active=True).select_related('category')
        context['products'] = products
        context['products_json'] = [
            {
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'unit_price': str(product.unit_price),
                'is_vatable': product.is_vatable,
                'category_id': product.category_id,
                'category_name': product.category.name if product.category else '',
                'product_type': product.product_type,
                'product_type_label': product.get_product_type_display(),
            }
            for product in products
        ]
        context['next_numbers'] = {value: Document.generate_next_number(value) for value, _label in Document.DocumentType.choices}
        context['next_number_url'] = reverse('document-next-number')
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        if formset.is_valid():
            form.instance.number = Document.generate_next_number(form.cleaned_data['document_type'])
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            self.object.calculate_totals()
            self.object.generate_pdf()
            self.object.save(update_fields=['subtotal', 'vat_amount', 'total_amount', 'pdf_file', 'updated_at'])
            messages.success(self.request, f'{self.object.get_document_type_display()} {self.object.number} saved and PDF generated successfully.')
            return HttpResponseRedirect(self.get_success_url())
        return self.form_invalid(form)


class DocumentUpdateView(StaffRequiredMixin, UpdateView):
    model = Document
    form_class = DocumentForm
    template_name = 'documents/document_form.html'
    success_url = reverse_lazy('document-list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = DocumentItemFormSet(self.request.POST, instance=self.object)
        else:
            context['formset'] = DocumentItemFormSet(instance=self.object)
        context['title'] = 'Update Document'
        products = Product.objects.filter(is_active=True).select_related('category')
        context['products'] = products
        context['products_json'] = [
            {
                'id': product.id,
                'name': product.name,
                'description': product.description,
                'unit_price': str(product.unit_price),
                'is_vatable': product.is_vatable,
                'category_id': product.category_id,
                'category_name': product.category.name if product.category else '',
                'product_type': product.product_type,
                'product_type_label': product.get_product_type_display(),
            }
            for product in products
        ]
        context['next_numbers'] = {}
        context['next_number_url'] = reverse('document-next-number')
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        if formset.is_valid():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
            self.object.calculate_totals()
            self.object.generate_pdf()
            self.object.save()
            messages.success(self.request, 'Document updated and PDF regenerated successfully.')
            return HttpResponseRedirect(self.get_success_url())
        return self.form_invalid(form)


class DocumentDeleteView(StaffRequiredMixin, DeleteView):
    model = Document
    template_name = 'documents/document_confirm_delete.html'
    context_object_name = 'document'
    success_url = reverse_lazy('document-list')

    def form_valid(self, form):
        document_label = f'{self.object.get_document_type_display()} {self.object.number}'
        messages.success(self.request, f'{document_label} was deleted successfully.')
        return super().form_valid(form)


class ConvertQuoteToInvoiceView(StaffRequiredMixin, View):
    def post(self, request, pk):
        quote = get_object_or_404(Document, pk=pk, document_type=Document.DocumentType.QUOTE)
        invoice = Document.objects.create(
            document_type=Document.DocumentType.INVOICE,
            client=quote.client,
            issue_date=quote.issue_date,
            due_date=quote.due_date,
            status=Document.Status.UNPAID,
            reference=quote.reference or f'Converted from {quote.number}',
            vat_mode=quote.vat_mode,
            vat_rate=quote.vat_rate,
            notes=quote.notes,
            terms=quote.terms,
        )
        for item in quote.items.all():
            DocumentItem.objects.create(
                document=invoice,
                product=item.product,
                description=item.description,
                details=item.details,
                quantity=item.quantity,
                unit_price=item.unit_price,
                is_vatable=item.is_vatable,
                discount=item.discount,
            )
        invoice.calculate_totals()
        invoice.generate_pdf()
        invoice.save()
        messages.success(request, f'Quote {quote.number} was converted to invoice {invoice.number}.')
        return redirect(reverse('document-detail', kwargs={'pk': invoice.pk}))


class NextDocumentNumberView(StaffRequiredMixin, View):
    def get(self, request):
        document_type = request.GET.get('type', Document.DocumentType.QUOTE)
        valid_types = {choice[0] for choice in Document.DocumentType.choices}
        if document_type not in valid_types:
            document_type = Document.DocumentType.QUOTE
        return JsonResponse({'document_type': document_type, 'number': Document.generate_next_number(document_type)})


class ProductListView(StaffRequiredMixin, ListView):
    model = Product
    template_name = 'documents/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        queryset = Product.objects.select_related('category').order_by('category__name', 'name')
        query = self.request.GET.get('q')
        category = self.request.GET.get('category')
        product_type = self.request.GET.get('type')
        if query:
            queryset = queryset.filter(Q(name__icontains=query) | Q(description__icontains=query))
        if category:
            queryset = queryset.filter(category_id=category)
        if product_type:
            queryset = queryset.filter(product_type=product_type)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = ProductCategory.objects.order_by('name')
        context['search_query'] = self.request.GET.get('q', '')
        context['selected_category'] = self.request.GET.get('category', '')
        context['selected_type'] = self.request.GET.get('type', '')
        context['product_type_choices'] = Product.ProductType.choices
        return context


class ProductCreateView(StaffRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'documents/product_form.html'
    success_url = reverse_lazy('product-list')

    def form_valid(self, form):
        messages.success(self.request, 'Product saved successfully.')
        return super().form_valid(form)


class ProductUpdateView(StaffRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'documents/product_form.html'
    success_url = reverse_lazy('product-list')

    def form_valid(self, form):
        messages.success(self.request, 'Product updated successfully.')
        return super().form_valid(form)


class ProductDeleteView(StaffRequiredMixin, DeleteView):
    model = Product
    template_name = 'documents/product_confirm_delete.html'
    context_object_name = 'product'
    success_url = reverse_lazy('product-list')


class ProductCategoryCreateView(StaffRequiredMixin, CreateView):
    model = ProductCategory
    form_class = ProductCategoryForm
    template_name = 'documents/category_form.html'
    success_url = reverse_lazy('product-list')

    def form_valid(self, form):
        messages.success(self.request, 'Product category saved successfully.')
        return super().form_valid(form)
