from django.db import migrations, models

TEXT = {
    'en': {
        'seo_title': 'Kopi Sangit - Bawah Langit | Pure Coffee Powder from Our Own Farm',
        'map_link_label': 'Google Maps',
    },
    'id': {
        'seo_title': 'Kopi Sangit - Bawah Langit | Kopi Bubuk Murni dari Kebun Sendiri',
        'map_link_label': 'Buka di Google Maps',
    },
    'zh': {
        'seo_title': 'Kopi Sangit - Bawah Langit | 自家农场的纯咖啡粉',
        'map_link_label': '在 Google 地图中打开',
    },
    'ko': {
        'seo_title': 'Kopi Sangit - Bawah Langit | 자체 농장에서 만든 순수 커피 파우더',
        'map_link_label': 'Google 지도에서 보기',
    },
}


def fill_text(apps, schema_editor):
    SiteText = apps.get_model('site_content', 'SiteText')
    rows = SiteText.objects.using(schema_editor.connection.alias)
    for language, fields in TEXT.items():
        rows.filter(language=language, seo_title='').update(seo_title=fields['seo_title'])
        rows.filter(language=language, map_link_label='').update(map_link_label=fields['map_link_label'])


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0003_add_zh_ko_languages'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitetext',
            name='map_link_label',
            field=models.CharField(default='', max_length=60, verbose_name='Contact: map link'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='seo_title',
            field=models.CharField(default='', max_length=120, verbose_name='Browser tab title'),
        ),
        migrations.RunPython(fill_text, migrations.RunPython.noop),
    ]

