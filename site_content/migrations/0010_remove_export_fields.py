from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0009_quiz'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='sitetext',
            name='export_eyebrow',
        ),
        migrations.RemoveField(
            model_name='sitetext',
            name='export_title',
        ),
        migrations.RemoveField(
            model_name='sitetext',
            name='nav_export',
        ),
        migrations.AlterField(
            model_name='sitetext',
            name='export_description',
            field=models.TextField(blank=True, default='', verbose_name='Products: buying info'),
        ),
    ]
