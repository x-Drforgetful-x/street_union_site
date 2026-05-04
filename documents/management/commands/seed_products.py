from decimal import Decimal

from django.core.management.base import BaseCommand

from documents.models import Product, ProductCategory


TYPE_BY_CATEGORY = {
    'Website Maintenance': 'service',
    'Web Design': 'service',
    'Graphic Design': 'design',
    'Hosting Servers': 'hosting',
    'Printing and Branding': 'product',
    'Clothing Supply': 'product',
    'Domain Registration': 'hosting',
    'Company Profile Designs': 'design',
    'Labour': 'labour',
    'Call Out Fees': 'callout',
    'Mockup Designs': 'design',
}


PRODUCT_DATA = {
    "Website Maintenance": [
        ("Monthly Website Updates", "Monthly updates, backups, security checks, plugin checks, and small content changes.", "850.00"),
        ("Website Speed Check", "Basic website performance check with image, cache, and page speed recommendations.", "450.00"),
        ("Emergency Website Fix", "Urgent support for broken pages, contact forms, layout issues, or small website errors.", "650.00"),
    ],
    "Web Design": [
        ("One Page Website", "Clean one-page business website with hero section, services, about, gallery, and contact section.", "3500.00"),
        ("Business Website", "Multi-section business website with responsive layout, contact form, and polished UI design.", "6500.00"),
        ("E-commerce Website Setup", "Online store setup with categories, product pages, cart layout, checkout flow, and admin basics.", "12000.00"),
    ],
    "Graphic Design": [
        ("Social Media Poster", "Creative poster design for Facebook, Instagram, WhatsApp, or digital adverts.", "250.00"),
        ("Business Card Design", "Print-ready business card design with front and back layout.", "350.00"),
        ("Flyer Design", "Professional flyer design for promotions, services, menus, or events.", "450.00"),
    ],
    "Hosting Servers": [
        ("Starter Hosting Setup", "Hosting setup for small business websites with email-ready configuration guidance.", "1200.00"),
        ("Business Hosting Setup", "Hosting setup for a professional website with SSL, email routing guidance, and basic DNS setup.", "2200.00"),
        ("Website Migration", "Move website files, database, and basic settings from one host to another.", "1500.00"),
    ],
    "Printing and Branding": [
        ("A2 Poster Print", "High-quality A2 poster print setup for promotions, boards, and display advertising.", "180.00"),
        ("Vinyl Sticker Print", "Custom vinyl sticker printing and branding preparation.", "350.00"),
        ("Pull-up Banner Design", "Print-ready pull-up banner artwork design for brand displays and events.", "750.00"),
    ],
    "Clothing Supply": [
        ("Plain T-shirt Supply", "Supply of plain T-shirts for branding, uniforms, events, or promotions.", "120.00"),
        ("Branded Golf Shirt", "Golf shirt supply with branding setup notes for logo placement.", "280.00"),
        ("PPE Clothing Supply", "Supply of PPE items such as workwear, safety vests, and branded uniform items.", "350.00"),
    ],
    "Domain Registration": [
        (".co.za Domain Registration", "Domain registration setup for South African business websites.", "150.00"),
        ("Domain DNS Setup", "DNS setup for website, email, SSL, and domain routing.", "450.00"),
        ("Domain Transfer Support", "Assistance with moving a domain from one provider to another.", "650.00"),
    ],
    "Company Profile Designs": [
        ("Basic Company Profile", "Clean PDF company profile with about, services, mission, vision, and contact page.", "1800.00"),
        ("Premium Company Profile", "Premium visual company profile with designed pages, brand sections, service blocks, and print-ready PDF.", "3500.00"),
        ("Company Profile Update", "Update an existing profile with new content, contact details, services, or layout cleanup.", "950.00"),
    ],
    "Labour": [
        ("On-site Labour Per Hour", "General labour fee for on-site setup, installation assistance, packaging, or support.", "250.00"),
        ("Half Day Labour", "Half-day labour support for installations, setup, delivery support, or event branding.", "850.00"),
        ("Full Day Labour", "Full-day labour support for installations, setup, delivery support, or event branding.", "1500.00"),
    ],
    "Call Out Fees": [
        ("Local Call Out Fee", "Call out fee for nearby client visits, inspections, consultations, or technical support.", "350.00"),
        ("After Hours Call Out", "Call out fee for urgent support after normal business hours.", "650.00"),
        ("Site Inspection Fee", "On-site inspection for branding, signage, IT support, or project planning.", "500.00"),
    ],
    "Mockup Designs": [
        ("Logo Mockup", "Realistic logo mockup presentation for client approval and brand previews.", "250.00"),
        ("Clothing Mockup", "T-shirt, golf shirt, hoodie, or uniform mockup with logo placement.", "350.00"),
        ("Product Branding Mockup", "Mockup for packaging, stickers, signage, banners, or printed marketing material.", "450.00"),
    ],
}


class Command(BaseCommand):
    help = "Create starter product categories and products for the quote/invoice dropdown."

    def handle(self, *args, **options):
        created_categories = 0
        created_products = 0

        for category_name, products in PRODUCT_DATA.items():
            category, category_created = ProductCategory.objects.get_or_create(
                name=category_name,
                defaults={
                    "description": f"Products and services for {category_name.lower()}.",
                    "is_active": True,
                },
            )
            if category_created:
                created_categories += 1

            for name, description, price in products:
                product, product_created = Product.objects.get_or_create(
                    category=category,
                    name=name,
                    defaults={
                        "description": description,
                        "unit_price": Decimal(price),
                        "is_vatable": True,
                        "is_active": True,
                        "product_type": TYPE_BY_CATEGORY.get(category_name, "service"),
                    },
                )
                if not product.product_type:
                    product.product_type = TYPE_BY_CATEGORY.get(category_name, "service")
                    product.save(update_fields=["product_type"])
                if product_created:
                    created_products += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete: {created_categories} categories and {created_products} products created."
        ))
