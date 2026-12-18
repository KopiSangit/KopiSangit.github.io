from django.core.management.base import BaseCommand
from django.db import transaction

from site_content.models import (
    About, AboutFeature, Activity, ContactDetails, Hero, JourneyQuote, JourneyStep, Product, QuizQuestion, QuizResult,
    SiteText, Statistic,
)

PRICES = {1: (150000, 120), 2: (150000, 120), 3: (180000, 150)}
PRODUCT_BEANS = {1: "regular", 2: "dark", 3: "excelsa"}

CONTENT = {
    "en": {
        "text": dict(
            nav_about="About Us", nav_products="Products", nav_journey="Our Plantation",
            nav_contact="Contact", nav_quiz="Personality Quiz", quiz_title="Find Your Coffee Personality",
            scroll_label="Scroll",
            tagline="Kopi Sangit Bawah Langit — where every sip tells a journey from earth to sky.",
            products_eyebrow="Our Products", products_title="Sangit Coffee Powder",
            products_description="Premium coffee powder from our selected beans, processed with the best traditional methods.",
            products_cta="Order via WhatsApp",
            products_beans_label='Beans', products_powder_label='Powder', products_pack_label='per {grams} g pack',
            journey_eyebrow="Our Coffee Journey", journey_title="From Farm to Cup",
            export_description="Buy our coffee at the plantation or order online. Export orders are welcome.\nBulk orders are available. Please contact us via WhatsApp for details.",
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
            cta_products="View Products", cta_whatsapp="View Activities", image="hero/hero.webp",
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
            nav_contact="Kontak", nav_quiz="Kuis Kepribadian", quiz_title="Temukan Kepribadian Kopimu",
            scroll_label="Gulir",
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
            export_description="Beli kopi langsung di kebun atau pesan secara online. Kami juga menerima pesanan ekspor.\nTersedia pembelian dalam jumlah besar. Silakan hubungi kami melalui WhatsApp untuk informasi lebih lanjut.",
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
            cta_products="Lihat Produk", cta_whatsapp="Lihat Aktivitas", image="hero/hero.webp",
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
            nav_contact="联系我们", nav_quiz="性格测验", quiz_title="发现你的咖啡性格",
            scroll_label="向下滚动",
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
            cta_products="查看产品", cta_whatsapp="查看活动", image="hero/hero.webp",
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
            nav_contact="연락처", nav_quiz="성격 테스트", quiz_title="나의 커피 성격 찾기",
            scroll_label="스크롤",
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
            cta_products="제품 보기", cta_whatsapp="체험 활동 보기", image="hero/hero.webp",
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

FARM_MAPS = {
    "maps_link": "https://www.google.com/maps?cid=14727176026159420778",
    "maps_embed": "https://maps.google.com/maps?cid=14727176026159420778&output=embed",
    "google_review_url": "https://search.google.com/local/writereview?placeid=ChIJ0c8lXyx52TERapXhX5FwYcw",
}

QUIZ = {
    "en": {
        "text": dict(
            quiz_intro="Answer a few quick questions and find out which of our coffees matches your personality.",
            quiz_start="Start the quiz", quiz_progress="Question {n} of {total}",
            quiz_result_eyebrow="Your coffee personality is", quiz_order_button="Order on WhatsApp",
            quiz_retake="Retake the quiz",
            quiz_back="Previous question",
        ),
        "results": [
            ("regular", "Beanie", "Regular Coffee",
             "Beanie is cheerful, warm, friendly, and comforting. As the regular coffee persona, Beanie represents "
             "balance, familiarity, and everyday enjoyment. Beanie is energetic and welcoming, making it the perfect "
             "companion for daily coffee drinkers."),
            ("dark", "Noir", "Dark Coffee",
             "Noir is bold, confident, strong, and slightly mysterious. With a darker espresso-brown body and a knowing "
             "smirk, Noir embodies the intense, rich, and sophisticated character of dark coffee. Noir appeals to "
             "people who enjoy strong flavours and a more daring coffee experience."),
            ("excelsa", "Flora", "Excelsa Coffee",
             "Flora is playful, quirky, imaginative, and delightfully unique. Her colourful flowers, floating petals, "
             "and floral steam reflect Excelsa\u2019s unusual floral tasting notes. Flora represents curiosity, "
             "individuality, and the joy of discovering something unexpected."),
        ],
        "questions": [
            ("How do you like to start your morning?",
             "With a familiar routine and a warm cup", "Straight to the point, no time wasted",
             "However I feel like it, every day is different"),
            ("Your ideal weekend plan is\u2026",
             "Relaxing at home with friends and family", "Something challenging, like a long hike or a new skill",
             "Exploring a place I've never been before"),
            ("Pick a flavour you can't resist.",
             "Something sweet and comforting, like caramel", "Something rich and intense, like dark chocolate",
             "Something fruity or floral that surprises me"),
            ("How would your friends describe you?",
             "Warm and easy to talk to", "Confident and a little mysterious", "Creative and a bit quirky"),
            ("At a party, you are most likely\u2026",
             "Making sure everyone feels welcome", "Having a deep conversation in a quiet corner",
             "Starting a game nobody has heard of"),
            ("Which place feels most like you?",
             "A cosy caf\u00e9 where everyone knows my name", "A sleek city rooftop at night",
             "A garden full of wild, colourful flowers"),
            ("When you try something new, you\u2026",
             "Ease into it, one step at a time", "Go all in, the bolder the better",
             "Get excited, discovering new things is the best part"),
        ],
    },
    "id": {
        "text": dict(
            quiz_intro="Jawab beberapa pertanyaan singkat dan temukan kopi kami yang paling cocok dengan kepribadianmu.",
            quiz_start="Mulai kuis", quiz_progress="Pertanyaan {n} dari {total}",
            quiz_result_eyebrow="Kepribadian kopimu adalah", quiz_order_button="Pesan via WhatsApp",
            quiz_retake="Ulangi kuis",
            quiz_back="Pertanyaan sebelumnya",
        ),
        "results": [
            ("regular", "Beanie", "Kopi Reguler",
             "Beanie ceria, hangat, ramah, dan menenangkan. Sebagai persona kopi reguler, Beanie melambangkan "
             "keseimbangan, keakraban, dan kenikmatan sehari-hari. Beanie penuh energi dan bersahabat, menjadikannya "
             "teman yang sempurna bagi para penikmat kopi harian."),
            ("dark", "Noir", "Kopi Sangrai Gelap",
             "Noir berani, percaya diri, kuat, dan sedikit misterius. Dengan tubuh berwarna cokelat espresso yang lebih "
             "gelap dan senyum penuh arti, Noir mewujudkan karakter kopi sangrai gelap yang intens, kaya, dan berkelas. Noir "
             "cocok bagi mereka yang menyukai rasa kuat dan pengalaman kopi yang lebih berani."),
            ("excelsa", "Flora", "Kopi Excelsa",
             "Flora jenaka, unik, imajinatif, dan istimewa dengan caranya sendiri. Bunga-bunganya yang berwarna-warni, "
             "kelopak yang melayang, dan uap beraroma bunga mencerminkan cita rasa floral Excelsa yang tidak biasa. "
             "Flora melambangkan rasa ingin tahu, keunikan diri, dan kegembiraan menemukan sesuatu yang tak terduga."),
        ],
        "questions": [
            ("Bagaimana kamu suka memulai pagimu?",
             "Dengan rutinitas yang akrab dan secangkir minuman hangat", "Langsung ke intinya, tanpa membuang waktu",
             "Sesuai suasana hati, setiap hari berbeda"),
            ("Rencana akhir pekan idealmu adalah\u2026",
             "Bersantai di rumah bersama teman dan keluarga",
             "Sesuatu yang menantang, seperti mendaki jauh atau belajar keahlian baru",
             "Menjelajahi tempat yang belum pernah kukunjungi"),
            ("Pilih rasa yang tak bisa kamu tolak.",
             "Sesuatu yang manis dan menenangkan, seperti karamel", "Sesuatu yang kaya dan pekat, seperti cokelat hitam",
             "Sesuatu beraroma buah atau bunga yang mengejutkan"),
            ("Bagaimana teman-temanmu menggambarkan dirimu?",
             "Hangat dan mudah diajak bicara", "Percaya diri dan sedikit misterius", "Kreatif dan agak nyentrik"),
            ("Di sebuah pesta, kamu kemungkinan besar\u2026",
             "Memastikan semua orang merasa diterima", "Mengobrol serius di sudut yang tenang",
             "Memulai permainan yang belum pernah didengar siapa pun"),
            ("Tempat mana yang paling menggambarkan dirimu?",
             "Kafe nyaman tempat semua orang mengenal namaku", "Rooftop kota yang elegan di malam hari",
             "Taman penuh bunga liar yang berwarna-warni"),
            ("Saat mencoba sesuatu yang baru, kamu\u2026",
             "Memulainya pelan-pelan, selangkah demi selangkah", "Langsung total, makin berani makin baik",
             "Bersemangat, menemukan hal baru adalah bagian terbaiknya"),
        ],
    },
    "zh": {
        "text": dict(
            quiz_intro="回答几个简单的问题，找出最适合你个性的咖啡。",
            quiz_start="开始测验", quiz_progress="第 {n} 题，共 {total} 题",
            quiz_result_eyebrow="你的咖啡性格是", quiz_order_button="通过 WhatsApp 订购",
            quiz_retake="重新测验",
            quiz_back="上一题",
        ),
        "results": [
            ("regular", "Beanie", "常规咖啡",
             "Beanie 开朗、温暖、友好，令人安心。作为常规咖啡的化身，Beanie 代表平衡、熟悉感和日常的享受。"
             "Beanie 充满活力、热情好客，是每天喝咖啡的人的完美伙伴。"),
            ("dark", "Noir", "深烘咖啡",
             "Noir 大胆、自信、强烈，还带着一丝神秘。它有着更深的浓缩咖啡棕色身体和意味深长的微笑，"
             "体现了深烘咖啡浓烈、醇厚而精致的个性。Noir 吸引那些喜欢浓郁风味、追求更大胆咖啡体验的人。"),
            ("excelsa", "Flora", "Excelsa 咖啡",
             "Flora 俏皮、古灵精怪、富有想象力，独特得令人欣喜。她色彩缤纷的花朵、飘落的花瓣和带着花香的蒸汽，"
             "展现了 Excelsa 与众不同的花香风味。Flora 代表好奇心、个性，以及发现意外惊喜的快乐。"),
        ],
        "questions": [
            ("你喜欢怎样开始你的早晨？",
             "熟悉的日常，配上一杯温暖的饮品", "直奔主题，不浪费一点时间", "看心情，每天都不一样"),
            ("你理想的周末计划是……",
             "和朋友家人在家里放松", "做点有挑战的事，比如长途徒步或学一项新技能", "去一个从没去过的地方探索"),
            ("选一种你无法抗拒的味道。",
             "甜美又安心的味道，比如焦糖", "浓郁强烈的味道，比如黑巧克力", "带来惊喜的果香或花香"),
            ("你的朋友会怎样形容你？",
             "温暖，容易亲近", "自信，又有点神秘", "有创意，还有点古怪"),
            ("在派对上，你最可能……",
             "确保每个人都感到被欢迎", "在安静的角落里深聊", "发起一个没人听说过的游戏"),
            ("哪个地方最像你？",
             "一家大家都认识我的温馨咖啡馆", "夜晚时尚的城市屋顶", "开满五彩野花的花园"),
            ("尝试新事物时，你会……",
             "慢慢来，一步一步适应", "全力以赴，越大胆越好", "兴奋不已，发现新事物是最棒的部分"),
        ],
    },
    "ko": {
        "text": dict(
            quiz_intro="간단한 질문 몇 가지에 답하고 나에게 꼭 맞는 커피를 찾아보세요.",
            quiz_start="퀴즈 시작", quiz_progress="{total}문항 중 {n}번째",
            quiz_result_eyebrow="당신의 커피 성격은", quiz_order_button="WhatsApp으로 주문하기",
            quiz_retake="다시 하기",
            quiz_back="이전 질문",
        ),
        "results": [
            ("regular", "Beanie", "레귤러 커피",
             "Beanie는 명랑하고 따뜻하며 친근하고 편안한 존재입니다. 레귤러 커피의 페르소나인 Beanie는 균형, 익숙함, "
             "그리고 일상의 즐거움을 상징합니다. 활기차고 다정한 Beanie는 매일 커피를 즐기는 분들에게 완벽한 동반자입니다."),
            ("dark", "Noir", "다크 로스트 커피",
             "Noir는 대담하고 자신감 넘치며 강렬하고, 약간 신비로운 존재입니다. 더 짙은 에스프레소 갈색의 몸과 "
             "의미심장한 미소를 지닌 Noir는 다크 로스트 커피의 강렬하고 풍부하며 세련된 개성을 담고 있습니다. Noir는 진한 맛과 "
             "더 과감한 커피 경험을 즐기는 분들에게 어울립니다."),
            ("excelsa", "Flora", "엑셀사 커피",
             "Flora는 장난기 많고 엉뚱하며 상상력이 풍부하고, 기분 좋게 독특한 존재입니다. 알록달록한 꽃, 흩날리는 "
             "꽃잎, 꽃향기를 머금은 김은 엑셀사의 특별한 플로럴 풍미를 보여줍니다. Flora는 호기심, 개성, 그리고 뜻밖의 "
             "무언가를 발견하는 기쁨을 상징합니다."),
        ],
        "questions": [
            ("아침을 어떻게 시작하는 걸 좋아하나요?",
             "익숙한 루틴과 따뜻한 한 잔으로", "곧바로 본론으로, 시간 낭비 없이", "그날 기분대로, 매일이 달라요"),
            ("이상적인 주말 계획은\u2026",
             "집에서 친구, 가족과 함께 여유롭게 보내기", "긴 하이킹이나 새로운 기술 배우기처럼 도전적인 일",
             "한 번도 가 본 적 없는 곳 탐험하기"),
            ("도저히 거부할 수 없는 맛을 골라 보세요.",
             "캐러멜처럼 달콤하고 편안한 맛", "다크 초콜릿처럼 진하고 강렬한 맛", "나를 놀라게 하는 과일 향이나 꽃 향"),
            ("친구들은 당신을 어떻게 표현하나요?",
             "따뜻하고 말 걸기 편한 사람", "자신감 있고 조금 신비로운 사람", "창의적이고 살짝 엉뚱한 사람"),
            ("파티에서 당신은 아마\u2026",
             "모두가 환영받는다고 느끼도록 챙겨요", "조용한 구석에서 깊은 대화를 나눠요",
             "아무도 들어 본 적 없는 게임을 시작해요"),
            ("어떤 장소가 가장 당신다운가요?",
             "모두가 내 이름을 아는 아늑한 카페", "밤의 세련된 도시 루프톱", "알록달록한 들꽃이 가득한 정원"),
            ("새로운 것을 시도할 때 당신은\u2026",
             "천천히, 한 걸음씩 익숙해져요", "올인해요, 과감할수록 좋아요", "설레요, 새로운 것을 발견하는 게 가장 즐거워요"),
        ],
    },
}

ACTIVITIES_TEXT = {
    "en": dict(activities_title="Activities at the Farm",
               activities_intro="Things you can do when you visit our plantation.", activities_note="Inquiries can be made on site.",
               activities_read_more="Read more…", activities_close="Close"),
    "id": dict(activities_title="Aktivitas di Kebun",
               activities_intro="Hal-hal yang bisa Anda lakukan saat berkunjung ke kebun kami.", activities_note="Pertanyaan dapat diajukan langsung di lokasi.",
               activities_read_more="Baca selengkapnya…", activities_close="Tutup"),
    "zh": dict(activities_title="农场活动",
               activities_intro="参观我们的种植园时可以体验的活动。", activities_note="如有疑问，请在现场咨询。",
               activities_read_more="阅读更多…", activities_close="关闭"),
    "ko": dict(activities_title="농장 체험 활동",
               activities_intro="농장을 방문하면 즐길 수 있는 활동입니다.", activities_note="문의는 현장에서 하실 수 있습니다.",
               activities_read_more="더 보기…", activities_close="닫기"),
}

ACTIVITIES = {
    "en": [
        ("Coffee Farm Educational Tour", "IDR 85K per person",
         "Discover the journey from nature to your cup. Learn how coffee is grown, harvested and processed, meet our stingless bees, and taste honey straight from the hive. The tour includes a welcome herbal drink, a traditional snack, a fresh cup of local coffee and rosella tea."),
        ("ATV Ride", "IDR 500K",
         "Ride an ATV along our jungle track through the farm. A body protector, a helmet and a guide are all included, so you can enjoy the trail safely."),
        ("Archery", "IDR 200K for 20 minutes",
         "Test your aim on our outdoor archery range, surrounded by nature. It's great for beginners and families, and our staff will show you how to shoot."),
        ("Air Softgun", "IDR 300K for 15 bullets",
         "Try target shooting with an air softgun on our outdoor range. It's a fun way to challenge your friends and see who has the steadiest hand."),
        ("Catapult Shoot", "",
         "Try a traditional game with a classic catapult. Aim at the targets and see how many you can hit. It's simple, fun and great for all ages."),
        ("Archery Tag", "IDR 200K, or IDR 250K for the tactical game",
         "Play a team game like dodgeball, but with bows and soft-tipped arrows. Full gear and protection are included, and a referee runs each game on our natural battleground."),
        ("Paintball", "Target shooting IDR 300K (25 shots), or combat IDR 350K (40 bullets)",
         "Practise on targets, or team up for a full paintball battle on our natural battleground. Combat includes a body protector, a helmet and a referee."),
    ],
    "id": [
        ("Tur Edukasi Kebun Kopi", "IDR 85K per orang",
         "Temukan perjalanan dari alam hingga ke cangkir Anda. Pelajari bagaimana kopi ditanam, dipanen, dan diolah, kenali lebah kelulut kami, dan cicipi madu langsung dari sarangnya. Tur ini sudah termasuk minuman herbal penyambutan, camilan tradisional, secangkir kopi lokal segar, dan teh rosela."),
        ("Naik ATV", "IDR 500K",
         "Kendarai ATV menyusuri jalur hutan di kebun kami. Pelindung badan, helm, dan pemandu sudah termasuk, sehingga Anda bisa menikmati jalurnya dengan aman."),
        ("Panahan", "IDR 200K untuk 20 menit",
         "Uji ketepatan bidikan Anda di arena panahan terbuka kami yang dikelilingi alam. Cocok untuk pemula dan keluarga, dan staf kami akan mengajari Anda cara memanah."),
        ("Air Softgun", "IDR 300K untuk 15 peluru",
         "Coba menembak sasaran dengan air softgun di arena terbuka kami. Cara seru untuk menantang teman dan melihat siapa yang tangannya paling mantap."),
        ("Tembak Ketapel", "",
         "Coba permainan tradisional dengan ketapel klasik. Bidik sasarannya dan lihat berapa banyak yang bisa Anda kenai. Sederhana, seru, dan cocok untuk segala usia."),
        ("Archery Tag", "IDR 200K, atau IDR 250K untuk permainan taktis",
         "Mainkan permainan tim seperti dodgeball, tetapi dengan busur dan anak panah berujung lunak. Perlengkapan dan pelindung lengkap sudah termasuk, dan setiap permainan dipimpin oleh wasit di arena alami kami."),
        ("Paintball", "Tembak sasaran IDR 300K (25 tembakan), atau pertempuran IDR 350K (40 peluru)",
         "Berlatih menembak sasaran, atau bentuk tim untuk pertempuran paintball penuh di arena alami kami. Mode pertempuran sudah termasuk pelindung badan, helm, dan wasit."),
    ],
    "zh": [
        ("咖啡农场教育之旅", "每人 IDR 85K",
         "探索从大自然到您杯中的旅程。了解咖啡如何种植、采收和加工，认识我们的无刺蜂，并品尝从蜂巢直接取出的蜂蜜。行程包含一杯迎宾草本饮品、一份传统小吃、一杯新鲜的本地咖啡和洛神花茶。"),
        ("全地形车骑行", "IDR 500K",
         "驾驶全地形车穿越农场里的丛林小道。护具、头盔和向导均已包含，让您安全地享受这段路线。"),
        ("射箭", "IDR 200K / 20 分钟",
         "在被大自然环绕的户外射箭场考验您的准头。非常适合初学者和家庭，我们的工作人员会教您如何射箭。"),
        ("气枪射击", "IDR 300K / 15 发子弹",
         "在我们的户外射击场用气枪体验打靶。这是和朋友一较高下的有趣方式，看看谁的手最稳。"),
        ("弹弓射击", "",
         "用经典弹弓体验一项传统游戏。瞄准目标，看看您能打中多少个。简单有趣，适合所有年龄。"),
        ("弓箭对战", "IDR 200K，战术模式 IDR 250K",
         "玩一场类似躲避球的团队游戏，但使用弓和软头箭。全套装备和护具均已包含，每场比赛都由裁判在我们的天然战场上主持。"),
        ("彩弹射击", "打靶 IDR 300K（25 发），对战 IDR 350K（40 发）",
         "练习打靶，或组队在我们的天然战场上来一场完整的彩弹对战。对战模式包含护具、头盔和裁判。"),
    ],
    "ko": [
        ("커피 농장 교육 투어", "1인당 IDR 85K",
         "자연에서 당신의 컵까지 이어지는 여정을 만나 보세요. 커피가 어떻게 재배되고 수확되며 가공되는지 배우고, 침 없는 벌을 만나고, 벌집에서 바로 나온 꿀을 맛보세요. 투어에는 웰컴 허브 음료, 전통 간식, 신선한 현지 커피 한 잔과 로젤 차가 포함됩니다."),
        ("ATV 라이딩", "IDR 500K",
         "농장 속 정글 트랙을 따라 ATV를 달려 보세요. 보호대, 헬멧, 가이드가 모두 포함되어 있어 안전하게 코스를 즐길 수 있습니다."),
        ("양궁", "20분 IDR 200K",
         "자연에 둘러싸인 야외 양궁장에서 실력을 시험해 보세요. 초보자와 가족에게 안성맞춤이며, 직원이 활 쏘는 법을 알려 드립니다."),
        ("에어소프트건", "15발 IDR 300K",
         "야외 사격장에서 에어소프트건으로 표적 사격을 해 보세요. 친구들과 겨루며 누구의 손이 가장 안정적인지 확인하는 재미있는 방법입니다."),
        ("새총 쏘기", "",
         "클래식 새총으로 전통 놀이를 즐겨 보세요. 표적을 겨냥해 몇 개나 맞힐 수 있는지 도전해 보세요. 간단하고 재미있으며 모든 연령에 좋습니다."),
        ("아처리 태그", "IDR 200K, 전술 게임은 IDR 250K",
         "피구와 비슷하지만 활과 끝이 부드러운 화살로 하는 팀 게임을 즐겨 보세요. 장비와 보호구가 모두 포함되며, 자연 속 경기장에서 심판이 매 경기를 진행합니다."),
        ("페인트볼", "표적 사격 IDR 300K(25발), 전투 IDR 350K(40발)",
         "표적으로 연습하거나, 팀을 이뤄 자연 속 경기장에서 본격적인 페인트볼 전투를 즐겨 보세요. 전투에는 보호대, 헬멧, 심판이 포함됩니다."),
    ],
}

MODELS = [SiteText, Hero, About, AboutFeature, Product, JourneyStep, JourneyQuote, Statistic, QuizQuestion,
          QuizResult, Activity, ContactDetails]


def seed_quiz(lang):
    for i, (bean, name, coffee, description) in enumerate(QUIZ[lang]["results"], 1):
        QuizResult.objects.create(language=lang, order=i, bean=bean, name=name, coffee=coffee, description=description)
    for i, (question, regular, dark, excelsa) in enumerate(QUIZ[lang]["questions"], 1):
        QuizQuestion.objects.create(language=lang, order=i, question=question, option_regular=regular,
                                    option_dark=dark, option_excelsa=excelsa)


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
            SiteText.objects.create(language=lang, **c["text"], **QUIZ[lang]["text"], **ACTIVITIES_TEXT[lang])
            Hero.objects.create(language=lang, **c["hero"])
            About.objects.create(language=lang, **c["about"])
            JourneyQuote.objects.create(language=lang, **c["quote"])
            for i, (icon, title, desc) in enumerate(c["about_features"], 1):
                AboutFeature.objects.create(language=lang, order=i, icon=icon, title=title, description=desc)
            for i, (name, badge, roast, desc, notes, image) in enumerate(c["products"], 1):
                price, grams = PRICES[i]
                Product.objects.create(language=lang, order=i, name=name, bean=PRODUCT_BEANS[i], badge=badge,
                                       roast_level=roast, description=desc, notes=notes, price=price, powder_price=price, pack_grams=grams, image=image)
            for i, (title, desc, image) in enumerate(c["steps"], 1):
                JourneyStep.objects.create(language=lang, order=i, legacy_number=i, title=title, description=desc,
                                           image=image)
            for i, (value, label) in enumerate(c["stats"], 1):
                Statistic.objects.create(language=lang, order=i, value=value, label=label)
            seed_quiz(lang)
            for i, (title, price, description) in enumerate(ACTIVITIES[lang], 1):
                Activity.objects.create(language=lang, order=i, title=title, price=price, description=description)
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

