from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0006_contact_links_and_card_languages'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='pack_grams',
            field=models.PositiveIntegerField(blank=True, help_text='e.g. 120', null=True, verbose_name='Pack size in grams'),
        ),
        migrations.AddField(
            model_name='product',
            name='price',
            field=models.PositiveIntegerField(blank=True, help_text='Price of one pack, e.g. 150000. Leave empty to hide the price.', null=True, verbose_name='Price in Rupiah (numbers only)'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='products_beans_label',
            field=models.CharField(blank=True, default='', max_length=40, verbose_name="Products: 'Beans' label"),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='products_pack_label',
            field=models.CharField(blank=True, default='', help_text='Shown after each price. {grams} becomes the pack size.', max_length=60, verbose_name='Products: pack size wording'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='products_powder_label',
            field=models.CharField(blank=True, default='', max_length=40, verbose_name="Products: 'Powder' label"),
        ),
    ]

