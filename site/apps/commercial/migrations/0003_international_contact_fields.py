from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('commercial', '0002_portuguese_field_labels'),
    ]

    operations = [
        migrations.AlterField(
            model_name='interestrequest',
            name='city',
            field=models.CharField(max_length=120, verbose_name='cidade / município'),
        ),
        migrations.AlterField(
            model_name='interestrequest',
            name='phone',
            field=models.CharField(blank=True, max_length=32, verbose_name='telefone/WhatsApp'),
        ),
        migrations.AlterField(
            model_name='interestrequest',
            name='state',
            field=models.CharField(max_length=80, verbose_name='estado / região'),
        ),
    ]
