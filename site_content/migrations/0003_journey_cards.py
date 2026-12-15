import django.db.models.deletion
from django.db import migrations, models

INDONESIAN = {
    "journey_stage": "Tahap", "journey_card_one": "{n} kartu", "journey_card_many": "{n} kartu",
    "journey_close": "Tutup", "journey_prev": "Tahap sebelumnya", "journey_next": "Tahap berikutnya",
    "journey_label_about": "Tentang tahap ini", "journey_label_how": "Cara ditanam",
    "journey_label_fact": "Fakta menarik", "journey_label_try": "Coba di sini", "journey_label_other": "Info lainnya",
}


def indonesian_labels(apps, schema_editor):
    apps.get_model("site_content", "SiteText").objects.filter(language="id").update(**INDONESIAN)


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0002_contact_section'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitetext',
            name='journey_card_many',
            field=models.CharField(default='{n} cards', max_length=30, verbose_name="Journey: '3 cards' (use {n})"),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_card_one',
            field=models.CharField(default='{n} card', max_length=30, verbose_name="Journey: '1 card' (use {n})"),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_close',
            field=models.CharField(default='Close', max_length=30, verbose_name='Journey: close button'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_label_about',
            field=models.CharField(default='About this stage', max_length=40, verbose_name='Card label: about this stage'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_label_fact',
            field=models.CharField(default='Fun fact', max_length=40, verbose_name='Card label: fun fact'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_label_how',
            field=models.CharField(default="How it's grown", max_length=40, verbose_name="Card label: how it's grown / made"),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_label_other',
            field=models.CharField(default='Good to know', max_length=40, verbose_name='Card label: other'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_label_try',
            field=models.CharField(default='Try it here', max_length=40, verbose_name='Card label: try it here'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_next',
            field=models.CharField(default='Next stage', max_length=40, verbose_name='Journey: next stage button'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_prev',
            field=models.CharField(default='Previous stage', max_length=40, verbose_name='Journey: previous stage button'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='journey_stage',
            field=models.CharField(default='Stage', max_length=30, verbose_name="Journey: the word 'Stage'"),
        ),
        migrations.CreateModel(
            name='JourneyCard',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('language', models.CharField(choices=[('en', 'EN'), ('id', 'ID')], default='en', max_length=5)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('order', models.PositiveIntegerField(default=0)),
                ('card_type', models.CharField(choices=[('about', 'About this stage'), ('how', "How it's grown / made"), ('fact', 'Fun fact'), ('try', 'Try it here'), ('other', 'Other')], default='about', max_length=10, verbose_name='Card type')),
                ('title', models.CharField(max_length=120)),
                ('text', models.TextField()),
                ('image', models.ImageField(blank=True, upload_to='journey/cards/', verbose_name='Photo (optional)')),
                ('step', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cards', to='site_content.journeystep', verbose_name='stage')),
            ],
            options={
                'ordering': ['step', 'order', 'id'],
            },
        ),
        migrations.RunPython(indonesian_labels, migrations.RunPython.noop),
    ]

