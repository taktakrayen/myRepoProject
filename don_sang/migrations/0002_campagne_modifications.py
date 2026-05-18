# Generated migration for adding campaign expiration and publication tracking

from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('don_sang', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='campagne',
            name='date_fin',
            field=models.DateField(blank=True, null=True, help_text="Date d'expiration de la campagne"),
        ),
        migrations.AddField(
            model_name='campagne',
            name='date_publication',
            field=models.DateTimeField(auto_now_add=True, default=django.utils.timezone.now, help_text='Date de publication'),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='campagne',
            name='date',
            field=models.DateField(help_text='Date de début de la campagne'),
        ),
    ]
