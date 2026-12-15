import os

from django.db import migrations, models


def migrate_contact_details_and_sales_text(apps, schema_editor):
    database = schema_editor.connection.alias
    ContactDetails = apps.get_model('site_content', 'ContactDetails')
    ContactDetails.objects.using(database).get_or_create(
        pk=1,
        defaults={
            'whatsapp_number': os.environ.get('WHATSAPP_NUMBER') or '6287876843686',
            'whatsapp_display': os.environ.get('WHATSAPP_DISPLAY') or '+62 878-7684-3686',
            'email': os.environ.get('CONTACT_EMAIL') or 'hello@kopisangit.com',
            'instagram_handle': os.environ.get('INSTAGRAM_HANDLE') or 'kopisangitbintan',
            'location_name': os.environ.get('LOCATION_NAME') or 'Kopi Sangit Bawah Langit',
            'location_address': os.environ.get('LOCATION_ADDRESS') or 'Bintan, Kepulauan Riau, Indonesia',
        },
    )

    SiteText = apps.get_model('site_content', 'SiteText')
    translations = {
        'en': {
            'nav_export': 'Buying & Export',
            'export_eyebrow': 'Buying & Export',
            'export_title': 'Buy On-site or Online',
            'export_description': 'Buy our coffee at the plantation or order online. Export orders are welcome.',
        },
        'id': {
            'nav_export': 'Pembelian & Ekspor',
            'export_eyebrow': 'Pembelian & Ekspor',
            'export_title': 'Beli di Lokasi atau Online',
            'export_description': 'Beli kopi langsung di kebun atau pesan secara online. Kami juga menerima pesanan ekspor.',
        },
    }
    for language, fields in translations.items():
        SiteText.objects.using(database).filter(language=language).update(**fields)


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='ContactDetails',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('whatsapp_number', models.CharField(blank=True, max_length=30, verbose_name='WhatsApp number (include country code)')),
                ('whatsapp_display', models.CharField(blank=True, max_length=40, verbose_name='WhatsApp number shown on the site')),
                ('email', models.EmailField(blank=True, max_length=254, verbose_name='Email address')),
                ('instagram_handle', models.CharField(blank=True, max_length=80, verbose_name='Instagram handle (without @)')),
                ('location_name', models.CharField(blank=True, max_length=120, verbose_name='Location name')),
                ('location_address', models.CharField(blank=True, max_length=255, verbose_name='Location address')),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.DeleteModel(
            name='ExportFeature',
        ),
        migrations.RenameField(
            model_name='about',
            old_name='eyebrow',
            new_name='small_heading',
        ),
        migrations.RunPython(migrate_contact_details_and_sales_text, migrations.RunPython.noop),
    ]

