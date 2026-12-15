from django.db import migrations, models

FARM_MAPS = {
    'maps_link': 'https://www.google.com/maps?cid=14727176026159420778',
    'maps_embed': 'https://maps.google.com/maps?cid=14727176026159420778&output=embed',
    'google_review_url': 'https://search.google.com/local/writereview?placeid=ChIJ0c8lXyx52TERapXhX5FwYcw',
}


def fill_farm_maps(apps, schema_editor):
    ContactDetails = apps.get_model('site_content', 'ContactDetails')
    rows = ContactDetails.objects.using(schema_editor.connection.alias)
    for field, value in FARM_MAPS.items():
        rows.filter(**{field: ''}).update(**{field: value})


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0005_merge_website_improvements_and_f1'),
    ]

    operations = [
        migrations.AddField(
            model_name='contactdetails',
            name='google_review_url',
            field=models.URLField(blank=True, help_text='Google Business Profile > Ask for reviews. Empty = no review card.', max_length=300, verbose_name='Google review link'),
        ),
        migrations.AddField(
            model_name='contactdetails',
            name='maps_embed',
            field=models.URLField(blank=True, help_text='Google Maps > Share > Embed a map > copy only the src="..." URL. Empty = built from the name and address.', max_length=500, verbose_name='Google Maps embed URL'),
        ),
        migrations.AddField(
            model_name='contactdetails',
            name='maps_link',
            field=models.URLField(blank=True, help_text='Opens the map app. Empty = search for the name and address above.', max_length=300, verbose_name='Google Maps link'),
        ),
        migrations.AlterField(
            model_name='journeycard',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.RunPython(fill_farm_maps, migrations.RunPython.noop),
    ]

