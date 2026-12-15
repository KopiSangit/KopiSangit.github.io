from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0011_activities'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitetext',
            name='activities_close',
            field=models.CharField(default='Close', max_length=40, verbose_name='Activities page: close button of the pop-up'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='activities_read_more',
            field=models.CharField(default='Read more…', max_length=60, verbose_name='Activities page: read more link'),
        ),
    ]
