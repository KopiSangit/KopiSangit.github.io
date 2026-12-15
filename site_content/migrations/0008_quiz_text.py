from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0007_product_prices'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitetext',
            name='nav_quiz',
            field=models.CharField(default='Personality Quiz', max_length=60, verbose_name='Menu: personality quiz'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_title',
            field=models.CharField(default='Find Your Coffee Personality', max_length=120, verbose_name='Quiz page: title'),
        ),
    ]
