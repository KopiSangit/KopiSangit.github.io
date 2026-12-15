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
    About, AboutFeature, ContactDetails, Hero, JourneyQuote, JourneyStep, Product, SiteText, Statistic,
)

# F2: price of one pack (Rupiah) and pack size (grams), by product position; the same in every language.
PRICES = {1: (150000, 120), 2: (150000, 120), 3: (180000, 150)}

CONTENT = {
    "en": {
        "text": dict(
            nav_about="About Us", nav_products="Products", nav_journey="Our Plantation",
            nav_export="Buying & Export", nav_contact="Contact", scroll_label="Scroll",
            tagline="Kopi Sangit Bawah Langit — where every sip tells a journey from earth to sky.",
            products_eyebrow="Our Products", products_title="Sangit Coffee Powder",
            products_description="Premium coffee powder from our selected beans, processed with the best traditional methods.",
            products_cta="Order via WhatsApp",
            products_beans_label='Beans', products_powder_label='Powder', products_pack_label='per {grams} g pack',
            journey_eyebrow="Our Coffee Journey", journey_title="From Farm to Cup",
            export_eyebrow="Buying & Export", export_title="Buy On-site or Online",
            export_description="Visit us to buy in person, or contact us online. Export orders are welcome.\nBulk orders are available. Please contact us via WhatsApp for details.",
            contact_eyebrow="Contact", contact_title="Get in Touch",
            contact_description="We are ready to answer your questions about our products, prices, and partnership opportunities.",
            map_title="Our Location", map_link_label="Google Maps",
            review_title="Google Review", review_cta="Rate your visit", hours_title="Opening Hours",
            seo_title="Kopi Sangit - Bawah Langit | Pure Coffee Powder from Our Own Farm",
            footer_description="Pure 100% coffee powder from our own farm. Available for export and import with guaranteed quality.",
            copyright="© {year} Kopi Sangit. All rights reserved.",
        ),
        "hero": dict(
            badge="Local Coffee MSME · Own Plantation", title="Kopi Sangit", subtitle="Bawah Langit",
            description="From our own coffee plantation, processed with love, presented as pure coffee powder with rich flavors and authentic Indonesian aroma.",
            cta_products="View Products", cta_whatsapp="WhatsApp Us", image="hero/hero.webp",
        ),
        "about": dict(
            small_heading="For the World", title="From Our Own Land,",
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
            ('Coffee bushes', 'Our coffee cherries take about 4 to 5 months to ripen, and they are picked one by one by hand, only when they turn fully red. Look closely and you\'ll find two kinds of beans: most cherries hold two flat-sided beans, while some hold a single, rounder bean that locals call "male" coffee. Nothing goes to waste, because the dried cherry skins become cascara and the leaves are brewed into a tea.', 'journey/step-1-plant.webp'),
            ('Manual roasting', "The beans are carefully sorted first, so that only the best ones go on to be processed. They are then dried over smoke, which gives them a subtle smoky character before they are roasted by hand. Raw coffee beans have almost no smell, and the rich coffee aroma only appears once they're roasted.", 'journey/step-2-harvest.webp'),
            ('Machine roasting', 'A roasting machine turns the beans in a heated drum, which roasts every bean evenly and gives the same result from batch to batch. The roaster watches the temperature and listens for the "first crack," a popping sound that tells them how far along the roast is. Machine roasting lets the café roast larger batches quickly while keeping the flavour consistent.', 'journey/step-3-roast.webp'),
            ('Stingless bees', "Bees live alongside our coffee bushes and pollinate the coffee flowers as they feed, which helps the plants produce more cherries. In return, the coffee blossoms give the bees a rich source of nectar. It's a simple, natural partnership that keeps our farm sustainable.", 'journey/step-4-pack.webp'),
        ],
        "quote": dict(
            quote="Every coffee bean we pick is the result of hard work and sincere love for the earth.",
            author="Owner of Kopi Sangit Plantation", image="journey/quote.webp",
        ),
        "stats": [
            ("100%", "Pure Coffee Without Additives"), ("5 Ha+", "Coffee Plantation Area"),
            ("3 Variants", "Signature Products"), ("24/7", "WhatsApp Service"),
        ],
    },
    "id": {
        "text": dict(
            nav_about="Tentang Kami", nav_products="Produk", nav_journey="Kebun Kami",
            nav_export="Pembelian & Ekspor", nav_contact="Kontak", scroll_label="Gulir",
            tagline="Kopi Sangit Bawah Langit — di mana setiap tegukan menceritakan perjalanan dari bumi ke langit.",
            products_eyebrow="Produk Kami", products_title="Bubuk Kopi Sangit",
            products_description="Bubuk kopi premium dari biji pilihan kebun kami, diproses dengan metode tradisional terbaik.",
            products_cta="Pesan via WhatsApp",
            products_beans_label='Biji', products_powder_label='Bubuk', products_pack_label='per kemasan {grams} g',
            journey_eyebrow="Perjalanan Kopi Kami", journey_title="Dari Kebun ke Cangkir",
            journey_stage="Tahap", journey_card_one="{n} kartu", journey_card_many="{n} kartu",
            journey_close="Tutup", journey_prev="Tahap sebelumnya", journey_next="Tahap berikutnya",
            journey_label_about="Tentang tahap ini", journey_label_how="Cara ditanam",
            journey_label_fact="Fakta menarik", journey_label_try="Coba di sini", journey_label_other="Info lainnya",
            export_eyebrow="Pembelian & Ekspor", export_title="Beli di Lokasi atau Online",
            export_description="Kunjungi kami untuk membeli langsung atau hubungi kami untuk pemesanan online. Pesanan ekspor juga tersedia.\nTersedia pembelian dalam jumlah besar. Silakan hubungi kami melalui WhatsApp untuk informasi lebih lanjut.",
            contact_eyebrow="Kontak", contact_title="Hubungi Kami",
            contact_description="Kami siap menjawab pertanyaan Anda tentang produk, harga, dan peluang kemitraan kami.",
            map_title="Lokasi Kami", map_link_label="Buka di Google Maps",
            review_title="Ulasan Google", review_cta="Beri ulasan", hours_title="Jam Buka",
            seo_title="Kopi Sangit - Bawah Langit | Kopi Bubuk Murni dari Kebun Sendiri",
            footer_description="Kopi bubuk murni 100% dari kebun sendiri. Tersedia untuk ekspor dan impor dengan kualitas terjamin.",
            copyright="© {year} Kopi Sangit. Semua hak dilindungi.",
        ),
        "hero": dict(
            badge="UMKM Kopi Lokal · Kebun Sendiri", title="Kopi Sangit", subtitle="Bawah Langit",
            description="Dari kebun kopi kami sendiri, diolah dengan penuh cinta, hadir sebagai kopi bubuk murni yang kaya rasa dan aroma sejati nusantara.",
            cta_products="Lihat Produk", cta_whatsapp="WhatsApp Kami", image="hero/hero.webp",
        ),
        "about": dict(
            small_heading="Bagi Dunia.", title="Dari Tanah Kita Sendiri,",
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
            ("Kopi Sangit Reguler", "Terlaris", "Sangrai Sedang",
             "Profil rasa seimbang antara keasaman ringan dan body yang penuh. Cocok untuk seduhan harian yang memuaskan.",
             "Cokelat, Karamel, Sedikit Manis", "products/regular.webp"),
            ("Kopi Sangit Hitam", "Khas", "Sangrai Gelap",
             "Sangrai dalam, rasa pahit yang kuat dan berkarakter. Untuk jiwa-jiwa pemberani yang mencintai kopi pekat.",
             "Cokelat Hitam, Berasap, Kuat", "products/dark.webp"),
            ("Kopi Sangit Excelsa", "Premium", "Sangrai Terang-Sedang",
             "Varietas excelsa lokal dengan karakter unik. Aroma buah dan bunga yang memanjakan indera.",
             "Buah, Bunga, Seperti Anggur", "products/excelsa.webp"),
        ],
        "steps": [
            ('Pohon Kopi', 'Buah kopi kami membutuhkan waktu sekitar 4 hingga 5 bulan untuk matang. Buah-buah tersebut dipetik satu per satu dengan tangan hanya ketika sudah benar-benar berwarna merah. Jika diperhatikan dengan saksama, terdapat dua jenis biji kopi: sebagian besar buah kopi memiliki dua biji berbentuk pipih, sementara sebagian lainnya hanya memiliki satu biji yang lebih bulat, yang oleh masyarakat setempat disebut kopi “jantan”. Tidak ada yang terbuang, karena kulit buah kopi yang telah dikeringkan diolah menjadi cascara, sedangkan daunnya diseduh menjadi teh.', 'journey/step-1-plant.webp'),
            ('Penyangraian Manual', 'Biji kopi disortir dengan teliti terlebih dahulu agar hanya biji terbaik yang diproses. Setelah itu, biji dikeringkan dengan asap, sehingga menghasilkan aroma khas berasap yang lembut sebelum disangrai secara manual. Biji kopi mentah hampir tidak memiliki aroma, dan aroma kopi yang kaya baru muncul setelah biji disangrai.', 'journey/step-2-harvest.webp'),
            ('Penyangraian dengan Mesin', 'Mesin sangrai memutar biji kopi di dalam drum yang dipanaskan, sehingga setiap biji matang secara merata dan menghasilkan cita rasa yang konsisten dari satu batch ke batch berikutnya. Penyangrai memantau suhu dan mendengarkan bunyi “first crack”, yaitu suara letupan yang menandakan tingkat kematangan biji kopi. Penyangraian dengan mesin memungkinkan kafe menyangrai biji dalam jumlah lebih besar dengan cepat, sekaligus menjaga cita rasanya tetap konsisten.', 'journey/step-3-roast.webp'),
            ('Lebah', 'Lebah hidup berdampingan dengan pohon-pohon kopi kami dan membantu menyerbuki bunga kopi saat mencari makan. Proses ini membantu tanaman menghasilkan lebih banyak buah kopi. Sebagai gantinya, bunga kopi menyediakan sumber nektar yang melimpah bagi lebah. Ini merupakan hubungan alami yang sederhana dan membantu menjaga keberlanjutan perkebunan kami.', 'journey/step-4-pack.webp'),
        ],
        "quote": dict(
            quote="Setiap biji kopi yang kami petik adalah hasil dari kerja keras dan cinta yang tulus terhadap bumi.",
            author="Pemilik Kebun Kopi Sangit", image="journey/quote.webp",
        ),
        "stats": [
            ("100%", "Kopi Murni Tanpa Campuran"), ("5 Ha+", "Luas Kebun Kopi"),
            ("3 Varian", "Produk Unggulan"), ("24/7", "Layanan via WhatsApp"),
        ],
    },
    "zh": {
        "text": dict(
            nav_about="关于我们", nav_products="产品", nav_journey="我们的种植园",
            nav_export="购买与出口", nav_contact="联系我们", scroll_label="向下滚动",
            tagline="Kopi Sangit Bawah Langit —— 每一口咖啡，都讲述着从大地到天空的旅程。",
            products_eyebrow="我们的产品", products_title="Sangit 咖啡粉",
            products_description="精选自家咖啡豆制成的优质咖啡粉，以最好的传统工艺加工。",
            products_cta="通过 WhatsApp 订购",
            products_beans_label='咖啡豆', products_powder_label='咖啡粉', products_pack_label='每包 {grams} 克',
            journey_eyebrow="我们的咖啡之旅", journey_title="从农场到杯中",
            journey_stage="阶段", journey_card_one="{n} 张卡片", journey_card_many="{n} 张卡片",
            journey_close="关闭", journey_prev="上一阶段", journey_next="下一阶段",
            journey_label_about="关于这个阶段", journey_label_how="种植方式",
            journey_label_fact="趣味知识", journey_label_try="现场体验", journey_label_other="其他信息",
            export_eyebrow="购买与出口", export_title="现场购买或在线订购",
            export_description="可在种植园直接购买，也可在线订购。欢迎出口订单。\n我们提供批量采购服务，详情请通过 WhatsApp 联系我们。",
            contact_eyebrow="联系方式", contact_title="与我们联系",
            contact_description="我们随时解答您关于产品、价格和合作机会的问题。",
            map_title="我们的位置", map_link_label="在 Google 地图中打开",
            review_title="Google 评价", review_cta="为您的到访评分", hours_title="营业时间",
            seo_title="Kopi Sangit - Bawah Langit | 自家农场的纯咖啡粉",
            footer_description="来自自家农场的 100% 纯咖啡粉。品质有保障，可供出口与进口。",
            copyright="© {year} Kopi Sangit. 版权所有。",
        ),
        "hero": dict(
            badge="本地咖啡小微企业 · 自有种植园", title="Kopi Sangit", subtitle="Bawah Langit",
            description="来自我们自己的咖啡种植园，用心加工，制成风味浓郁、带有地道印尼香气的纯咖啡粉。",
            cta_products="查看产品", cta_whatsapp="WhatsApp 联系我们", image="hero/hero.webp",
        ),
        "about": dict(
            small_heading="走向世界", title="源自我们自己的土地，",
            description="Kopi Sangit 源于对土地与咖啡的深厚热爱。我们的咖啡种植园在广阔的天空下延展，世代以当地智慧悉心照料，孕育出高品质的咖啡豆。作为一家以诚信和品质为本的小微企业，我们提供不含任何添加剂的纯咖啡粉——从采摘、加工，直接送到您手中。",
            stat_value="7+", stat_label="年咖啡加工经验", image="about/about.webp",
        ),
        "about_features": [
            ("🌿", "自有种植园", "完全自主管理的咖啡种植园"),
            ("☕", "纯咖啡粉", "100% 纯正，无添加"),
            ("🤝", "本地小微企业", "助力当地农民"),
            ("✈️", "可供出口", "面向全球市场"),
        ],
        "products": [
            ("Kopi Sangit Regular", "畅销", "中度烘焙",
             "在柔和酸度与饱满醇厚之间取得平衡，适合日常冲泡。",
             "巧克力, 焦糖, 微甜", "products/regular.webp"),
            ("Kopi Sangit Dark", "招牌", "深度烘焙",
             "深度烘焙，苦味浓烈而鲜明，献给热爱浓咖啡的勇敢之人。",
             "黑巧克力, 烟熏, 浓烈", "products/dark.webp"),
            ("Kopi Sangit Excelsa", "精品", "浅中度烘焙",
             "本地 Excelsa 品种，风格独特，果香与花香令人愉悦。",
             "果香, 花香, 酒香", "products/excelsa.webp"),
        ],
        "steps": [
            ('咖啡树', '我们的咖啡果大约需要 4 到 5 个月才能成熟，只有在完全变红时，才会被一颗一颗地手工采摘。仔细观察会发现两种咖啡豆：大多数咖啡果里有两颗扁平的豆子，少数只有一颗较圆的豆子，当地人称之为“公豆”。我们不浪费任何部分：晒干的咖啡果皮可制成咖啡果皮茶（cascara），咖啡叶则用来泡茶。', 'journey/step-1-plant.webp'),
            ('手工烘焙', '咖啡豆会先经过仔细挑选，只有最好的豆子才会进入加工。随后，豆子以烟熏的方式干燥，带出淡淡的烟熏风味，再以手工烘焙。生咖啡豆几乎没有气味，浓郁的咖啡香气要在烘焙之后才会出现。', 'journey/step-2-harvest.webp'),
            ('机器烘焙', '烘焙机在加热的滚筒中翻动咖啡豆，让每一颗豆子受热均匀，每一批的风味都保持一致。烘焙师会留意温度，并倾听“一爆”的声音——这种爆裂声能告诉他们烘焙进行到了哪个阶段。机器烘焙让咖啡馆能够快速烘焙更大批量的咖啡豆，同时保持风味稳定。', 'journey/step-3-roast.webp'),
            ('无刺蜂', '无刺蜂与我们的咖啡树比邻而居，在采食花蜜时为咖啡花授粉，帮助咖啡树结出更多果实。作为回报，咖啡花为它们提供丰富的花蜜。这是一种简单而自然的共生关系，让我们的农场得以持续发展。', 'journey/step-4-pack.webp'),
        ],
        "quote": dict(
            quote="我们采摘的每一颗咖啡豆，都是辛勤劳动和对大地真挚热爱的结晶。",
            author="Kopi Sangit 种植园主", image="journey/quote.webp",
        ),
        "stats": [
            ("100%", "纯咖啡，无添加"), ("5 公顷+", "咖啡种植面积"),
            ("3 款", "招牌产品"), ("24/7", "WhatsApp 服务"),
        ],
    },
    "ko": {
        "text": dict(
            nav_about="회사 소개", nav_products="제품", nav_journey="우리 농장",
            nav_export="구매 및 수출", nav_contact="연락처", scroll_label="스크롤",
            tagline="Kopi Sangit Bawah Langit — 한 모금마다 땅에서 하늘까지의 여정을 이야기합니다.",
            products_eyebrow="우리 제품", products_title="Sangit 커피 파우더",
            products_description="엄선한 원두로 만든 프리미엄 커피 파우더, 최고의 전통 방식으로 가공했습니다.",
            products_cta="WhatsApp으로 주문",
            products_beans_label='원두', products_powder_label='파우더', products_pack_label='({grams}g 1팩 기준)',
            journey_eyebrow="우리의 커피 여정", journey_title="농장에서 컵까지",
            journey_stage="단계", journey_card_one="카드 {n}장", journey_card_many="카드 {n}장",
            journey_close="닫기", journey_prev="이전 단계", journey_next="다음 단계",
            journey_label_about="이 단계에 대해", journey_label_how="재배 방법",
            journey_label_fact="재미있는 사실", journey_label_try="여기서 체험하기", journey_label_other="알아두면 좋은 점",
            export_eyebrow="구매 및 수출", export_title="현장 구매 또는 온라인 주문",
            export_description="농장에서 직접 구매하거나 온라인으로 주문하세요. 수출 주문도 환영합니다.\n대량 구매도 가능합니다. 자세한 내용은 WhatsApp으로 문의해 주세요.",
            contact_eyebrow="연락처", contact_title="문의하기",
            contact_description="제품, 가격, 파트너십 기회에 관한 궁금한 점에 언제든지 답해 드립니다.",
            map_title="오시는 길", map_link_label="Google 지도에서 보기",
            review_title="Google 리뷰", review_cta="방문 후기 남기기", hours_title="영업시간",
            seo_title="Kopi Sangit - Bawah Langit | 자체 농장에서 만든 순수 커피 파우더",
            footer_description="자체 농장에서 생산한 100% 순수 커피 파우더. 품질을 보장하며 수출입이 가능합니다.",
            copyright="© {year} Kopi Sangit. 모든 권리 보유.",
        ),
        "hero": dict(
            badge="로컬 커피 소상공인 · 자체 농장", title="Kopi Sangit", subtitle="Bawah Langit",
            description="우리 커피 농장에서 정성껏 가공하여, 풍부한 맛과 인도네시아 본연의 향을 담은 순수 커피 파우더로 선보입니다.",
            cta_products="제품 보기", cta_whatsapp="WhatsApp 문의", image="hero/hero.webp",
        ),
        "about": dict(
            small_heading="세계를 향해", title="우리 땅에서,",
            description="Kopi Sangit은 땅과 커피에 대한 깊은 사랑에서 시작되었습니다. 탁 트인 하늘 아래 펼쳐진 우리 커피 농장은 대대로 이어진 지역의 지혜로 가꾸어져 고품질 커피 원두를 길러냅니다. 정직과 품질을 바탕으로 한 소상공인으로서, 첨가물 없는 순수 커피 파우더를 수확과 가공을 거쳐 여러분의 손에 직접 전해 드립니다.",
            stat_value="7+", stat_label="년 커피 가공 경력", image="about/about.webp",
        ),
        "about_features": [
            ("🌿", "자체 농장", "직접 관리하는 커피 농장"),
            ("☕", "순수 커피 파우더", "100% 순수, 무첨가"),
            ("🤝", "지역 소상공인", "지역 농부와 함께 성장"),
            ("✈️", "수출 가능", "글로벌 시장 공급 가능"),
        ],
        "products": [
            ("Kopi Sangit Regular", "베스트셀러", "미디엄 로스트",
             "은은한 산미와 풍부한 바디감의 균형 잡힌 맛. 매일 즐기는 커피로 제격입니다.",
             "초콜릿, 캐러멜, 은은한 단맛", "products/regular.webp"),
            ("Kopi Sangit Dark", "시그니처", "다크 로스트",
             "깊게 로스팅하여 쓴맛이 강하고 진합니다. 진한 커피를 사랑하는 분께.",
             "다크 초콜릿, 스모키, 진한 맛", "products/dark.webp"),
            ("Kopi Sangit Excelsa", "프리미엄", "라이트-미디엄 로스트",
             "독특한 개성의 로컬 엑셀사 품종. 과일과 꽃 향이 감각을 즐겁게 합니다.",
             "과일향, 꽃향, 와인 같은 풍미", "products/excelsa.webp"),
        ],
        "steps": [
            ('커피나무', '우리 커피 체리는 익는 데 약 4~5개월이 걸리며, 완전히 빨갛게 익었을 때만 하나하나 손으로 땁니다. 자세히 보면 두 종류의 원두가 있습니다. 대부분의 체리에는 납작한 원두가 두 알 들어 있지만, 일부에는 더 둥근 원두가 한 알만 들어 있는데, 현지에서는 이를 ‘수컷’ 커피라고 부릅니다. 버려지는 것은 하나도 없습니다. 말린 체리 껍질은 카스카라가 되고, 잎은 차로 우려 마십니다.', 'journey/step-1-plant.webp'),
            ('핸드 로스팅', '먼저 원두를 꼼꼼하게 선별해 가장 좋은 원두만 가공합니다. 그다음 연기로 건조해 은은한 스모키 풍미를 더한 뒤, 손으로 직접 로스팅합니다. 생두에는 향이 거의 없으며, 풍부한 커피 향은 로스팅을 거친 뒤에야 비로소 나타납니다.', 'journey/step-2-harvest.webp'),
            ('머신 로스팅', '로스팅 머신은 가열된 드럼 안에서 원두를 굴려 모든 원두를 고르게 볶고, 매번 같은 결과를 냅니다. 로스터는 온도를 지켜보며, 로스팅이 얼마나 진행되었는지 알려 주는 ‘1차 크랙’의 톡톡 튀는 소리에 귀를 기울입니다. 머신 로스팅 덕분에 카페는 많은 양의 원두를 빠르게 볶으면서도 맛을 일정하게 유지할 수 있습니다.', 'journey/step-3-roast.webp'),
            ('침 없는 벌', '침 없는 벌들은 우리 커피나무 곁에서 함께 살며, 꽃꿀을 먹는 동안 커피꽃의 수분을 도와 더 많은 열매가 맺히게 합니다. 그 대가로 커피꽃은 벌들에게 풍부한 꽃꿀을 제공합니다. 이는 우리 농장을 지속 가능하게 해 주는 소박하고 자연스러운 공생 관계입니다.', 'journey/step-4-pack.webp'),
        ],
        "quote": dict(
            quote="우리가 따는 커피 원두 한 알 한 알은 땀과 땅에 대한 진심 어린 사랑의 결실입니다.",
            author="Kopi Sangit 농장 주인", image="journey/quote.webp",
        ),
        "stats": [
            ("100%", "첨가물 없는 순수 커피"), ("5 ha+", "커피 농장 면적"),
            ("3종", "시그니처 제품"), ("24/7", "WhatsApp 상담"),
        ],
    },
}

# The farm's own Google Maps listing (Place ID ChIJ0c8lXyx52TERapXhX5FwYcw).
FARM_MAPS = {
    "maps_link": "https://www.google.com/maps?cid=14727176026159420778",
    "maps_embed": "https://maps.google.com/maps?cid=14727176026159420778&output=embed",
    "google_review_url": "https://search.google.com/local/writereview?placeid=ChIJ0c8lXyx52TERapXhX5FwYcw",
}

MODELS = [SiteText, Hero, About, AboutFeature, Product, JourneyStep, JourneyQuote, Statistic, ContactDetails]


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
                price, grams = PRICES[i]
                Product.objects.create(language=lang, order=i, name=name, badge=badge, roast_level=roast,
                                       description=desc, notes=notes, price=price, pack_grams=grams, image=image)
            for i, (title, desc, image) in enumerate(c["steps"], 1):
                JourneyStep.objects.create(language=lang, order=i, title=title, description=desc, image=image)
            for i, (value, label) in enumerate(c["stats"], 1):
                Statistic.objects.create(language=lang, order=i, value=value, label=label)
            self.stdout.write(self.style.SUCCESS(f"{lang}: content created."))
        ContactDetails.objects.get_or_create(
            pk=1,
            defaults={
                "whatsapp_number": "6287876843686",
                "whatsapp_display": "+62 878-7684-3686",
                "email": "hello@kopisangit.com",
                "instagram_handle": "kopisangitbintan",
                "location_name": "Kopi Sangit Bawah Langit",
                "location_address": "Bintan, Kepulauan Riau, Indonesia",
                **FARM_MAPS,
            },
        )
