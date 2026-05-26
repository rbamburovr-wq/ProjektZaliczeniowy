from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="ExchangeRate",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(db_index=True, max_length=3)),
                ("name", models.CharField(max_length=128)),
                ("rate", models.DecimalField(decimal_places=4, max_digits=12)),
                ("effective_date", models.DateField(db_index=True)),
                ("table", models.CharField(default="A", max_length=8)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-effective_date", "code"],
                "unique_together": {("code", "effective_date", "table")},
            },
        ),
    ]
