from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0010_remove_export_fields'),
    ]

    operations = [
        migrations.CreateModel(
            name='Activity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('language', models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('order', models.PositiveIntegerField(default=0)),
                ('title', models.CharField(max_length=120)),
                ('price_per_minute', models.PositiveIntegerField(blank=True, help_text='e.g. 5000. Leave empty to hide the cost.', null=True, verbose_name='Cost per minute in Rupiah (numbers only)')),
                ('description', models.TextField(blank=True)),
                ('image', models.ImageField(blank=True, upload_to='activities/')),
                ('is_active', models.BooleanField(default=True, verbose_name='Show on site')),
            ],
            options={
                'verbose_name': 'activity',
                'verbose_name_plural': 'activities',
                'ordering': ['language', 'order', 'id'],
                'abstract': False,
            },
        ),
        migrations.AddField(
            model_name='sitetext',
            name='activities_intro',
            field=models.TextField(blank=True, default='Things you can do when you visit our plantation.', verbose_name='Activities page: intro'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='activities_note',
            field=models.CharField(default='Inquiries can be made on site.', max_length=200, verbose_name='Activities page: caption under the cards'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='activities_price_label',
            field=models.CharField(default='{price} / minute', help_text='{price} becomes the cost per minute, e.g. Rp 5.000.', max_length=60, verbose_name='Activities page: cost wording'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='activities_title',
            field=models.CharField(default='Activities at the Farm', max_length=120, verbose_name='Activities page: title'),
        ),
        migrations.AlterField(
            model_name='hero',
            name='cta_whatsapp',
            field=models.CharField(max_length=60, verbose_name='Button 2 (activities page)'),
        ),
    ]
