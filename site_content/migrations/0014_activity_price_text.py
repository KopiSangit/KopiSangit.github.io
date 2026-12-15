from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0013_fill_quiz_and_activities_text'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='activity',
            name='price_per_minute',
        ),
        migrations.RemoveField(
            model_name='sitetext',
            name='activities_price_label',
        ),
        migrations.AddField(
            model_name='activity',
            name='price',
            field=models.CharField(blank=True, help_text='Shown exactly as written, e.g. IDR 200K for 20 minutes. Leave empty to hide the price.', max_length=120, verbose_name='Price'),
        ),
    ]
