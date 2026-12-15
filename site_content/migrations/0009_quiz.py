import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0008_quiz_text'),
    ]

    operations = [
        migrations.CreateModel(
            name='QuizQuestion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('language', models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('order', models.PositiveIntegerField(default=0)),
                ('question', models.CharField(max_length=255)),
                ('option_regular', models.CharField(max_length=160, verbose_name='Answer for Regular')),
                ('option_dark', models.CharField(max_length=160, verbose_name='Answer for Dark')),
                ('option_excelsa', models.CharField(max_length=160, verbose_name='Answer for Excelsa')),
            ],
            options={
                'verbose_name': 'quiz question',
                'ordering': ['language', 'order', 'id'],
                'abstract': False,
            },
        ),
        migrations.CreateModel(
            name='QuizResult',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('language', models.CharField(choices=[('en', 'EN'), ('id', 'ID'), ('zh', '中文'), ('ko', '한국어')], default='en', max_length=5)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('order', models.PositiveIntegerField(default=0)),
                ('bean', models.CharField(choices=[('regular', 'Regular'), ('dark', 'Dark'), ('excelsa', 'Excelsa')], max_length=10, verbose_name='Coffee')),
                ('name', models.CharField(max_length=60, verbose_name='Personality name')),
                ('coffee', models.CharField(help_text='Shown under the name and used in the WhatsApp message.', max_length=80, verbose_name='Coffee name')),
                ('description', models.TextField()),
                ('video', models.FileField(blank=True, help_text='A short looping clip, ideally under 3 MB. Other languages use the English video unless they have their own.', upload_to='quiz/', validators=[django.core.validators.FileExtensionValidator(['mp4'])], verbose_name='Video (MP4)')),
            ],
            options={
                'verbose_name': 'quiz result',
                'ordering': ['language', 'order', 'id'],
                'abstract': False,
            },
        ),
        migrations.AddField(
            model_name='contactdetails',
            name='quiz_whatsapp_message',
            field=models.CharField(blank=True, default="Hi! I took the coffee personality quiz and I'd like to buy {coffee} beans.", help_text='Filled in for the visitor after the quiz, in every language; they still press Send themselves. {coffee} becomes the English coffee name of their result. Empty = WhatsApp opens with no message.', max_length=255, verbose_name='Quiz: WhatsApp message (English)'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_intro',
            field=models.TextField(default='Answer a few quick questions and find out which of our coffees matches your personality.', verbose_name='Quiz page: intro'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_order_button',
            field=models.CharField(default='Order on WhatsApp', max_length=60, verbose_name='Quiz page: WhatsApp button'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_progress',
            field=models.CharField(default='Question {n} of {total}', help_text='{n} becomes the question number and {total} the number of questions.', max_length=60, verbose_name='Quiz page: progress'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_result_eyebrow',
            field=models.CharField(default='Your coffee personality is', max_length=80, verbose_name='Quiz page: result heading'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_retake',
            field=models.CharField(default='Retake the quiz', max_length=60, verbose_name='Quiz page: retake button'),
        ),
        migrations.AddField(
            model_name='sitetext',
            name='quiz_start',
            field=models.CharField(default='Start the quiz', max_length=60, verbose_name='Quiz page: start button'),
        ),
    ]
