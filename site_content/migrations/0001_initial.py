from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AboutFeature",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("order", models.PositiveIntegerField(default=0)),
                ("icon", models.CharField(max_length=8, verbose_name="Icon (emoji)")),
                ("title", models.CharField(max_length=80)),
                ("description", models.CharField(max_length=160)),
            ],
            options={
                "ordering": ["language", "order", "id"],
                "abstract": False,
            },
        ),
        migrations.CreateModel(
            name="ExportFeature",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("order", models.PositiveIntegerField(default=0)),
                ("icon", models.CharField(max_length=8, verbose_name="Icon (emoji)")),
                ("title", models.CharField(max_length=80)),
                ("description", models.TextField()),
            ],
            options={
                "ordering": ["language", "order", "id"],
                "abstract": False,
            },
        ),
        migrations.CreateModel(
            name="JourneyStep",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("order", models.PositiveIntegerField(default=0)),
                ("title", models.CharField(max_length=120)),
                ("description", models.TextField()),
                ("image", models.ImageField(blank=True, upload_to="journey/")),
            ],
            options={
                "ordering": ["language", "order", "id"],
                "abstract": False,
            },
        ),
        migrations.CreateModel(
            name="Product",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("order", models.PositiveIntegerField(default=0)),
                ("name", models.CharField(max_length=120)),
                ("badge", models.CharField(blank=True, max_length=40)),
                ("roast_level", models.CharField(max_length=60)),
                ("description", models.TextField()),
                (
                    "notes",
                    models.CharField(
                        blank=True,
                        max_length=255,
                        verbose_name="Tasting notes (comma separated)",
                    ),
                ),
                ("image", models.ImageField(blank=True, upload_to="products/")),
                (
                    "is_active",
                    models.BooleanField(default=True, verbose_name="Show on site"),
                ),
            ],
            options={
                "ordering": ["language", "order", "id"],
                "abstract": False,
            },
        ),
        migrations.CreateModel(
            name="PublishLog",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("user", models.CharField(blank=True, max_length=150)),
                ("ok", models.BooleanField(default=False)),
                ("message", models.TextField(blank=True)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="Statistic",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("order", models.PositiveIntegerField(default=0)),
                ("value", models.CharField(max_length=20)),
                ("label", models.CharField(max_length=80)),
            ],
            options={
                "ordering": ["language", "order", "id"],
                "abstract": False,
            },
        ),
        migrations.CreateModel(
            name="About",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "eyebrow",
                    models.CharField(max_length=80, verbose_name="Small heading"),
                ),
                ("title", models.CharField(max_length=160)),
                ("description", models.TextField()),
                ("image", models.ImageField(blank=True, upload_to="about/")),
                (
                    "stat_value",
                    models.CharField(max_length=20, verbose_name="Badge number"),
                ),
                (
                    "stat_label",
                    models.CharField(max_length=60, verbose_name="Badge label"),
                ),
            ],
            options={
                "verbose_name": "about section",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("language",), name="about_one_per_language"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="Hero",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("badge", models.CharField(max_length=120)),
                ("title", models.CharField(max_length=120)),
                ("subtitle", models.CharField(max_length=120)),
                ("description", models.TextField()),
                ("image", models.ImageField(blank=True, upload_to="hero/")),
                (
                    "cta_products",
                    models.CharField(
                        max_length=60, verbose_name="Button 1 (scroll to products)"
                    ),
                ),
                (
                    "cta_whatsapp",
                    models.CharField(max_length=60, verbose_name="Button 2 (WhatsApp)"),
                ),
            ],
            options={
                "verbose_name": "hero banner",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("language",), name="hero_one_per_language"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="JourneyQuote",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("quote", models.TextField()),
                ("author", models.CharField(max_length=120)),
                ("image", models.ImageField(blank=True, upload_to="journey/")),
            ],
            options={
                "verbose_name": "journey quote",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("language",), name="quote_one_per_language"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="SiteText",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "language",
                    models.CharField(
                        choices=[("en", "EN"), ("id", "ID")], default="en", max_length=5
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "nav_about",
                    models.CharField(max_length=60, verbose_name="Menu: about"),
                ),
                (
                    "nav_products",
                    models.CharField(max_length=60, verbose_name="Menu: products"),
                ),
                (
                    "nav_journey",
                    models.CharField(
                        max_length=60, verbose_name="Menu: plantation / journey"
                    ),
                ),
                (
                    "nav_export",
                    models.CharField(max_length=60, verbose_name="Menu: export"),
                ),
                (
                    "nav_contact",
                    models.CharField(max_length=60, verbose_name="Menu: contact"),
                ),
                (
                    "scroll_label",
                    models.CharField(
                        max_length=30, verbose_name="Scroll hint under the banner"
                    ),
                ),
                (
                    "tagline",
                    models.CharField(max_length=255, verbose_name="Gold quote strip"),
                ),
                (
                    "products_eyebrow",
                    models.CharField(
                        max_length=80, verbose_name="Products: small heading"
                    ),
                ),
                (
                    "products_title",
                    models.CharField(max_length=120, verbose_name="Products: title"),
                ),
                (
                    "products_description",
                    models.TextField(verbose_name="Products: intro"),
                ),
                (
                    "products_cta",
                    models.CharField(
                        max_length=60, verbose_name="Products: order button"
                    ),
                ),
                (
                    "journey_eyebrow",
                    models.CharField(
                        max_length=80, verbose_name="Journey: small heading"
                    ),
                ),
                (
                    "journey_title",
                    models.CharField(max_length=120, verbose_name="Journey: title"),
                ),
                (
                    "export_eyebrow",
                    models.CharField(
                        max_length=80, verbose_name="Export: small heading"
                    ),
                ),
                (
                    "export_title",
                    models.CharField(max_length=120, verbose_name="Export: title"),
                ),
                ("export_description", models.TextField(verbose_name="Export: intro")),
                (
                    "contact_eyebrow",
                    models.CharField(
                        max_length=80, verbose_name="Contact: small heading"
                    ),
                ),
                (
                    "contact_title",
                    models.CharField(max_length=120, verbose_name="Contact: title"),
                ),
                (
                    "contact_description",
                    models.TextField(verbose_name="Contact: intro"),
                ),
                (
                    "map_title",
                    models.CharField(
                        max_length=80, verbose_name="Contact: map heading"
                    ),
                ),
                (
                    "footer_tagline",
                    models.CharField(
                        max_length=80, verbose_name="Footer: tagline under the name"
                    ),
                ),
                (
                    "footer_description",
                    models.TextField(verbose_name="Footer: description"),
                ),
                (
                    "footer_nav_title",
                    models.CharField(
                        max_length=60, verbose_name="Footer: links heading"
                    ),
                ),
                (
                    "footer_contact_title",
                    models.CharField(
                        max_length=60, verbose_name="Footer: contact heading"
                    ),
                ),
                (
                    "copyright",
                    models.CharField(
                        max_length=120, verbose_name="Footer: copyright (use {year})"
                    ),
                ),
            ],
            options={
                "verbose_name": "page text",
                "constraints": [
                    models.UniqueConstraint(
                        fields=("language",), name="sitetext_one_per_language"
                    )
                ],
            },
        ),
    ]

