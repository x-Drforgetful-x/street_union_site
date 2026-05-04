from django import forms
from django.forms import inlineformset_factory

from company.models import CompanyProfile

from .models import Document, DocumentItem, Product, ProductCategory


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = [
            'document_type', 'number', 'client', 'issue_date', 'due_date', 'status',
            'reference', 'vat_mode', 'vat_rate', 'notes', 'terms'
        ]
        widgets = {
            'issue_date': forms.DateInput(attrs={'type': 'date'}),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
            'terms': forms.Textarea(attrs={'rows': 3}),
            'number': forms.TextInput(attrs={'readonly': 'readonly'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        company = CompanyProfile.objects.order_by('-updated_at').first()
        if company and not self.instance.pk:
            self.fields['vat_mode'].initial = company.default_vat_mode
            self.fields['vat_rate'].initial = company.default_vat_rate
            self.fields['terms'].initial = company.payment_terms
        if not self.instance.pk:
            doc_type = self.data.get('document_type') or self.initial.get('document_type') or self.fields['document_type'].initial or Document.DocumentType.QUOTE
            self.fields['number'].initial = Document.generate_next_number(doc_type)
        self.fields['number'].required = False
        self.fields['number'].disabled = True

    def clean_number(self):
        if self.instance.pk:
            return self.instance.number
        document_type = self.cleaned_data.get('document_type') or self.data.get('document_type') or Document.DocumentType.QUOTE
        return Document.generate_next_number(document_type)


class DocumentItemForm(forms.ModelForm):
    category_filter = forms.ModelChoiceField(
        queryset=ProductCategory.objects.filter(is_active=True),
        required=False,
        label='Category',
        empty_label='Choose category first',
    )
    product_type_filter = forms.ChoiceField(
        choices=[('', 'All types')] + list(Product.ProductType.choices),
        required=False,
        label='Type',
    )

    class Meta:
        model = DocumentItem
        fields = ['category_filter', 'product_type_filter', 'product', 'description', 'details', 'quantity', 'unit_price', 'discount', 'is_vatable']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Extra details, sizes, colours, artwork notes, delivery notes, etc.'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.filter(is_active=True).select_related('category')
        self.fields['product'].required = False
        self.fields['product'].label = 'Product dropdown'
        self.fields['product'].empty_label = 'Type manually or choose a product'
        self.fields['description'].required = False
        self.fields['description'].label = 'Item name / description'
        self.fields['details'].required = False

    def clean(self):
        cleaned = super().clean()
        product = cleaned.get('product')
        description = cleaned.get('description')
        if product and not description:
            cleaned['description'] = product.name
        return cleaned


DocumentItemFormSet = inlineformset_factory(
    Document,
    DocumentItem,
    form=DocumentItemForm,
    extra=3,
    can_delete=True,
)


class ProductCategoryForm(forms.ModelForm):
    class Meta:
        model = ProductCategory
        fields = ['name', 'description', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'product_type', 'name', 'description', 'unit_price', 'is_vatable', 'is_active']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}
