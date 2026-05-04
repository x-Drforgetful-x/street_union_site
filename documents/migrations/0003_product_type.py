from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('documents', '0002_products_and_item_details'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='product_type',
            field=models.CharField(
                choices=[
                    ('service', 'Service'),
                    ('product', 'Product'),
                    ('labour', 'Labour'),
                    ('callout', 'Call Out Fee'),
                    ('design', 'Design / Mockup'),
                    ('hosting', 'Hosting / Domain'),
                ],
                default='service',
                max_length=30,
            ),
        ),
    ]
