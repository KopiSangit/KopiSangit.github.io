from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0002_update_content_and_contacts'),
    ]

    operations = [
        migrations.AlterField(
            model_name='about',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='aboutfeature',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='hero',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='journeyquote',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='journeystep',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='product',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='sitetext',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
        migrations.AlterField(
            model_name='statistic',
            name='language',
            field=models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5),
        ),
    ]

