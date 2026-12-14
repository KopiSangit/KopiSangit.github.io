"""
Fill an empty database with the content currently on kopisangitbintan.com
(English + Indonesian, copied on 14 Dec 2026). Images point to the files in media/.
Stage cards (F3) are left empty: the owner writes those in the dashboard.

    python manage.py seed_content           # only fills languages that are empty
    python manage.py seed_content --reset   # wipe the content and start again
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from site_content.models import (
    About, AboutFeature, ExportFeature, Hero, JourneyQuote, JourneyStep, Product, SiteText, Statistic,
)

CONTENT = {
    "en": {
        "text": dict(
            nav_about="About Us", nav_products="Products", nav_journey="Our Plantation",
            nav_export="Export & Import", nav_contact="Contact", scroll_label="Scroll",
            tagline="Kopi Sangit Bawah Langit — where every sip tells a journey from earth to sky.",
            products_eyebrow="Our Products", products_title="Sangit Coffee Powder",
            products_description="Premium coffee powder from our selected beans, processed with the best traditional methods.",
            products_cta="Order via WhatsApp",
            journey_eyebrow="Our Coffee Journey", journey_title="From Farm to Cup",
            export_eyebrow="Export & Import", export_title="Bring Kopi Sangit to the World",
            export_description="We are open for export and import collaboration opportunities.",
            contact_eyebrow="Contact", contact_title="Get in Touch",
            contact_description="We are ready to answer your questions about our products, prices, and partnership opportunities.",
            map_title="Our Location",
            review_title="Google Review", review_cta="Rate your visit", hours_title="Opening Hours",
            footer_description="Pure 100% coffee powder from our own farm. Available for export and import with guaranteed quality.",
            copyright="© {year} Kopi Sangit. All rights reserved.",
        ),
        "hero": dict(
            badge="Local Coffee MSME · Own Plantation", title="Kopi Sangit", subtitle="Bawah Langit",
            description="From our own coffee plantation, processed with love, presented as pure coffee powder with rich flavors and authentic Indonesian aroma.",
            cta_products="View Products", cta_whatsapp="WhatsApp Us", image="hero/hero.webp",
        ),
        "about": dict(
            eyebrow="For the World", title="From Our Own Land,",
            description="Kopi Sangit was born from a deep love for the land and coffee. Our coffee plantation stretches under the open sky, maintained through generations with local wisdom that produces high-quality coffee beans. As an MSME built on foundations of honesty and quality, we present pure coffee powder without additives — directly from picking, processing, to your hands.",
            stat_value="7+", stat_label="Years Processing Coffee", image="about/about.webp",
        ),
        "about_features": [
            ("🌿", "Own Plantation", "Fully managed coffee plantation"),
            ("☕", "Pure Coffee Powder", "100% pure, no additives"),
            ("🤝", "Local MSME", "Empowering local farmers"),
            ("✈️", "Export Ready", "Available for global market"),
        ],
        "products": [
            ("Kopi Sangit Regular", "Best Seller", "Medium Roast",
             "Balanced flavor profile between mild acidity and full body. Perfect for satisfying daily brewing.",
             "Chocolate, Caramel, Slightly Sweet", "products/regular.webp"),
            ("Kopi Sangit Dark", "Signature", "Dark Roast",
             "Deep roast with strong and bold bitter taste. For brave souls who love strong coffee.",
             "Dark Chocolate, Smoky, Bold", "products/dark.webp"),
            ("Kopi Sangit Excelsa", "Premium", "Light-Medium Roast",
             "Local excelsa variety with unique character. Fruity and floral aroma that delights the senses.",
             "Fruity, Floral, Wine-like", "products/excelsa.webp"),
        ],
        "steps": [
            ("Plant & Nurture", "Coffee beans are planted and nurtured in our own plantation using traditional methods proven to produce the best fruits.", "journey/step-1-plant.webp"),
            ("Selective Harvest", "Coffee cherries are picked selectively only when perfectly ripe — one by one with skilled farmers hands.", "journey/step-2-harvest.webp"),
            ("Process & Roast", "Beans are processed using wet or natural methods, then roasted at optimal temperature to lock in flavors.", "journey/step-3-roast.webp"),
            ("Grind & Pack", "Coffee is freshly ground and packed neatly, ready to be shipped across the country and even abroad.", "journey/step-4-pack.webp"),
        ],
        "quote": dict(
            quote="Every coffee bean we pick is the result of hard work and sincere love for the earth.",
            author="Owner of Kopi Sangit Plantation", image="journey/quote.webp",
        ),
        "stats": [
            ("100%", "Pure Coffee Without Additives"), ("5 Ha+", "Coffee Plantation Area"),
            ("3 Variants", "Signature Products"), ("24/7", "WhatsApp Service"),
        ],
        "export": [
            ("📦", "Minimum Order", "Flexible MOQ for resellers and distributors. Starting from 10 kg to container scale."),
            ("🎨", "Custom Packaging", "Plain or custom branded packaging available according to your business needs."),
            ("📋", "Certification", "Export documentation and product certification process can be facilitated."),
            ("🚚", "National Shipping", "Serving shipments to all regions of Indonesia with various courier services."),
        ],
    },
    "id": {
        "text": dict(
            nav_about="Tentang Kami", nav_products="Produk", nav_journey="Kebun Kami",
            nav_export="Ekspor & Impor", nav_contact="Kontak", scroll_label="Gulir",
            tagline="Kopi Sangit Bawah Langit — di mana setiap tegukan menceritakan perjalanan dari bumi ke langit.",
            products_eyebrow="Produk Kami", products_title="Bubuk Kopi Sangit",
            products_description="Bubuk kopi premium dari biji pilihan kebun kami, diproses dengan metode tradisional terbaik.",
            products_cta="Pesan via WhatsApp",
            journey_eyebrow="Perjalanan Kopi Kami", journey_title="Dari Kebun ke Cangkir",
            journey_stage="Tahap", journey_card_one="{n} kartu", journey_card_many="{n} kartu",
            journey_close="Tutup", journey_prev="Tahap sebelumnya", journey_next="Tahap berikutnya",
            journey_label_about="Tentang tahap ini", journey_label_how="Cara ditanam",
            journey_label_fact="Fakta menarik", journey_label_try="Coba di sini", journey_label_other="Info lainnya",
            export_eyebrow="Ekspor & Impor", export_title="Bawa Kopi Sangit ke Dunia",
            export_description="Kami terbuka untuk peluang kerja sama ekspor dan impor.",
            contact_eyebrow="Kontak", contact_title="Hubungi Kami",
            contact_description="Kami siap menjawab pertanyaan Anda tentang produk, harga, dan peluang kemitraan kami.",
            map_title="Lokasi Kami",
            review_title="Ulasan Google", review_cta="Beri ulasan", hours_title="Jam Buka",
            footer_description="Kopi bubuk murni 100% dari kebun sendiri. Tersedia untuk ekspor dan impor dengan kualitas terjamin.",
            copyright="© {year} Kopi Sangit. Semua hak dilindungi.",
        ),
        "hero": dict(
            badge="UMKM Kopi Lokal · Kebun Sendiri", title="Kopi Sangit", subtitle="Bawah Langit",
            description="Dari kebun kopi kami sendiri, diolah dengan penuh cinta, hadir sebagai kopi bubuk murni yang kaya rasa dan aroma sejati nusantara.",
            cta_products="Lihat Produk", cta_whatsapp="WhatsApp Kami", image="hero/hero.webp",
        ),
        "about": dict(
            eyebrow="Bagi Dunia.", title="Dari Tanah Kita Sendiri,",
            description="Kopi Sangit lahir dari kecintaan yang mendalam terhadap tanah dan kopi. Perkebunan kopi kami membentang di bawah langit terbuka, dipelihara dari generasi ke generasi dengan kearifan lokal yang menghasilkan biji kopi berkualitas tinggi. Sebagai UMKM yang dibangun di atas dasar kejujuran dan kualitas, kami menghadirkan bubuk kopi murni tanpa aditif — langsung dari memetik, memproses, hingga ke tangan Anda.",
            stat_value="7+", stat_label="Tahun Memproses Kopi", image="about/about.webp",
        ),
        "about_features": [
            ("🌿", "Kebun Sendiri", "Lahan kopi milik sendiri, terkelola penuh"),
            ("☕", "Kopi Bubuk Murni", "Tanpa campuran, asli 100%"),
            ("🤝", "UMKM Lokal", "Memberdayakan petani sekitar"),
            ("✈️", "Siap Ekspor", "Tersedia untuk pasar global"),
        ],
        "products": [
            ("Kopi Sangit Reguler", "Terlaris", "Medium Roast",
             "Profil rasa seimbang antara keasaman ringan dan body yang penuh. Cocok untuk seduhan harian yang memuaskan.",
             "Cokelat, Karamel, Sedikit Manis", "products/regular.webp"),
            ("Kopi Sangit Hitam", "Signature", "Dark Roast",
             "Sangrai dalam, rasa pahit yang kuat dan berkarakter. Untuk jiwa-jiwa pemberani yang mencintai kopi pekat.",
             "Dark Chocolate, Smoky, Bold", "products/dark.webp"),
            ("Kopi Sangit Excelsa", "Premium", "Light-Medium Roast",
             "Varietas excelsa lokal dengan karakter unik. Aroma buah dan floral yang memanjakan indera.",
             "Fruity, Floral, Wine-like", "products/excelsa.webp"),
        ],
        "steps": [
            ("Tanam & Rawat", "Biji kopi ditanam dan dirawat di kebun sendiri dengan cara tradisional yang terbukti menghasilkan buah terbaik.", "journey/step-1-plant.webp"),
            ("Panen Selektif", "Buah kopi dipetik secara selektif hanya saat matang sempurna — satu demi satu dengan tangan terampil petani.", "journey/step-2-harvest.webp"),
            ("Proses & Sangrai", "Biji diproses dengan metode wet atau natural, lalu disangrai pada suhu optimal untuk mengunci cita rasa.", "journey/step-3-roast.webp"),
            ("Giling & Kemas", "Kopi digiling segar dan dikemas rapi, siap dikirim ke seluruh penjuru negeri bahkan mancanegara.", "journey/step-4-pack.webp"),
        ],
        "quote": dict(
            quote="Setiap biji kopi yang kami petik adalah hasil dari kerja keras dan cinta yang tulus terhadap bumi.",
            author="Pemilik Kebun Kopi Sangit", image="journey/quote.webp",
        ),
        "stats": [
            ("100%", "Kopi Murni Tanpa Campuran"), ("5 Ha+", "Luas Kebun Kopi"),
            ("3 Varian", "Produk Unggulan"), ("24/7", "Layanan via WhatsApp"),
        ],
        "export": [
            ("📦", "Minimum Order", "MOQ fleksibel untuk reseller dan distributor. Mulai dari 10 kg hingga skala kontainer."),
            ("🎨", "Packaging Custom", "Tersedia packaging polos atau branding custom sesuai kebutuhan bisnis Anda."),
            ("📋", "Sertifikasi", "Proses pengurusan dokumen ekspor dan sertifikasi produk dapat difasilitasi."),
            ("🚚", "Pengiriman Nasional", "Melayani pengiriman ke seluruh wilayah Indonesia dengan berbagai jasa ekspedisi."),
        ],
    },
}

MODELS = [SiteText, Hero, About, AboutFeature, Product, JourneyStep, JourneyQuote, Statistic, ExportFeature]


class Command(BaseCommand):
    help = "Fill the database with the current kopisangitbintan.com content (EN + ID)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete all site content first.")

    @transaction.atomic
    def handle(self, *args, reset=False, **options):
        if reset:
            for model in MODELS:
                model.objects.all().delete()
        for lang, c in CONTENT.items():
            if SiteText.objects.filter(language=lang).exists():
                self.stdout.write(f"{lang}: already has content, skipped (use --reset to replace).")
                continue
            SiteText.objects.create(language=lang, **c["text"])
            Hero.objects.create(language=lang, **c["hero"])
            About.objects.create(language=lang, **c["about"])
            JourneyQuote.objects.create(language=lang, **c["quote"])
            for i, (icon, title, desc) in enumerate(c["about_features"], 1):
                AboutFeature.objects.create(language=lang, order=i, icon=icon, title=title, description=desc)
            for i, (name, badge, roast, desc, notes, image) in enumerate(c["products"], 1):
                Product.objects.create(language=lang, order=i, name=name, badge=badge, roast_level=roast,
                                       description=desc, notes=notes, image=image)
            for i, (title, desc, image) in enumerate(c["steps"], 1):
                JourneyStep.objects.create(language=lang, order=i, title=title, description=desc, image=image)
            for i, (value, label) in enumerate(c["stats"], 1):
                Statistic.objects.create(language=lang, order=i, value=value, label=label)
            for i, (icon, title, desc) in enumerate(c["export"], 1):
                ExportFeature.objects.create(language=lang, order=i, icon=icon, title=title, description=desc)
            self.stdout.write(self.style.SUCCESS(f"{lang}: content created."))
