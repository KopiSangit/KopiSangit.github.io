from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('site_content', '0021_quiz_back'),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='quizresult',
            constraint=models.UniqueConstraint(fields=('language', 'bean'), name='quiz_result_once_per_coffee'),
        ),
    ]
