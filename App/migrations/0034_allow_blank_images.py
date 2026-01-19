# Generated manually to allow blank images for dummy data

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('App', '0033_subject_room_number_subject_teacher_name'),
    ]

    operations = [
        migrations.AlterField(
            model_name='event',
            name='event_image',
            field=models.ImageField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='teacher',
            name='photo',
            field=models.ImageField(blank=True, null=True, upload_to='teachers/'),
        ),
    ]
