from django.db import migrations, models

INDONESIAN = {"review_title": "Ulasan Google", "review_cta": "Beri ulasan", "hours_title": "Jam Buka"}


def indonesian_labels(apps, schema_editor):
    apps.get_model("site_content", "SiteText").objects.filter(language="id").update(**INDONESIAN)


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='sitetext',
            name='footer_contact_title',
        ),
        migrations.RemoveField(
            model_name='sitetext',
            name='footer_nav_title',
        ),
        migrations.RemoveField(
            model_name='sitetext',
            name='footer_tagline',
        ),
        migrations.AddField(
            model_name='sitetext',
            name='contact_image',
            field=models.ImageField(blank=True, help_text='Full-width photo behind the contact section. Empty = the cherries photo.', upload_to='contact/', verbose_name='Contact: background photo'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='hours_title',
            field=models.CharField(default='Opening Hours', max_length=60, verbose_name='Contact: opening hours heading'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='opening_hours',
            field=models.TextField(blank=True, help_text="One line per row, e.g. 'Daily 08:00 – 17:00'. Leave empty to hide the box.", verbose_name='Contact: opening hours'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='review_cta',
            field=models.CharField(default='Rate your visit', max_length=80, verbose_name='Contact: review card text'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='review_title',
            field=models.CharField(default='Google Review', max_length=60, verbose_name='Contact: review card heading'),
        ),
        migrations.AlterField(
            model_name='sitetext',
            name='copyright',
            field=models.CharField(max_length=120, verbose_name='Bottom line: copyright (use {year})'),
        ),
        migrations.AlterField(
            model_name='sitetext',
            name='footer_description',
            field=models.TextField(help_text='Short description of the farm shown by Google under the page title.', verbose_name='Search description'),
        ),
        migrations.RunPython(indonesian_labels, migrations.RunPython.noop),
    ]

