from django.db import migrations

QUESTIONS = {
    'en': [
        (
            'How do you like to start your morning?',
            'With a familiar routine and a warm cup',
            'Straight to the point, no time wasted',
            'However I feel like it, every day is different',
        ),
        (
            'Your ideal weekend plan is…',
            'Relaxing at home with friends and family',
            'Something challenging, like a long hike or a new skill',
            "Exploring a place I've never been before",
        ),
        (
            "Pick a flavour you can't resist.",
            'Something sweet and comforting, like caramel',
            'Something rich and intense, like dark chocolate',
            'Something fruity or floral that surprises me',
        ),
        (
            'How would your friends describe you?',
            'Warm and easy to talk to',
            'Confident and a little mysterious',
            'Creative and a bit quirky',
        ),
        (
            'At a party, you are most likely…',
            'Making sure everyone feels welcome',
            'Having a deep conversation in a quiet corner',
            'Starting a game nobody has heard of',
        ),
        (
            'Which place feels most like you?',
            'A cosy café where everyone knows my name',
            'A sleek city rooftop at night',
            'A garden full of wild, colourful flowers',
        ),
        (
            'When you try something new, you…',
            'Ease into it, one step at a time',
            'Go all in, the bolder the better',
            'Get excited, discovering new things is the best part',
        ),
    ],
    'id': [
        (
            'Bagaimana kamu suka memulai pagimu?',
            'Dengan rutinitas yang akrab dan secangkir minuman hangat',
            'Langsung ke intinya, tanpa membuang waktu',
            'Sesuai suasana hati, setiap hari berbeda',
        ),
        (
            'Rencana akhir pekan idealmu adalah…',
            'Bersantai di rumah bersama teman dan keluarga',
            'Sesuatu yang menantang, seperti mendaki jauh atau belajar keahlian baru',
            'Menjelajahi tempat yang belum pernah kukunjungi',
        ),
        (
            'Pilih rasa yang tak bisa kamu tolak.',
            'Sesuatu yang manis dan menenangkan, seperti karamel',
            'Sesuatu yang kaya dan pekat, seperti cokelat hitam',
            'Sesuatu beraroma buah atau bunga yang mengejutkan',
        ),
        (
            'Bagaimana teman-temanmu menggambarkan dirimu?',
            'Hangat dan mudah diajak bicara',
            'Percaya diri dan sedikit misterius',
            'Kreatif dan agak nyentrik',
        ),
        (
            'Di sebuah pesta, kamu kemungkinan besar…',
            'Memastikan semua orang merasa diterima',
            'Mengobrol serius di sudut yang tenang',
            'Memulai permainan yang belum pernah didengar siapa pun',
        ),
        (
            'Tempat mana yang paling menggambarkan dirimu?',
            'Kafe nyaman tempat semua orang mengenal namaku',
            'Rooftop kota yang elegan di malam hari',
            'Taman penuh bunga liar yang berwarna-warni',
        ),
        (
            'Saat mencoba sesuatu yang baru, kamu…',
            'Memulainya pelan-pelan, selangkah demi selangkah',
            'Langsung total, makin berani makin baik',
            'Bersemangat, menemukan hal baru adalah bagian terbaiknya',
        ),
    ],
    'zh': [
        (
            '你喜欢怎样开始你的早晨？',
            '熟悉的日常，配上一杯温暖的饮品',
            '直奔主题，不浪费一点时间',
            '看心情，每天都不一样',
        ),
        (
            '你理想的周末计划是……',
            '和朋友家人在家里放松',
            '做点有挑战的事，比如长途徒步或学一项新技能',
            '去一个从没去过的地方探索',
        ),
        (
            '选一种你无法抗拒的味道。',
            '甜美又安心的味道，比如焦糖',
            '浓郁强烈的味道，比如黑巧克力',
            '带来惊喜的果香或花香',
        ),
        (
            '你的朋友会怎样形容你？',
            '温暖，容易亲近',
            '自信，又有点神秘',
            '有创意，还有点古怪',
        ),
        (
            '在派对上，你最可能……',
            '确保每个人都感到被欢迎',
            '在安静的角落里深聊',
            '发起一个没人听说过的游戏',
        ),
        (
            '哪个地方最像你？',
            '一家大家都认识我的温馨咖啡馆',
            '夜晚时尚的城市屋顶',
            '开满五彩野花的花园',
        ),
        (
            '尝试新事物时，你会……',
            '慢慢来，一步一步适应',
            '全力以赴，越大胆越好',
            '兴奋不已，发现新事物是最棒的部分',
        ),
    ],
    'ko': [
        (
            '아침을 어떻게 시작하는 걸 좋아하나요?',
            '익숙한 루틴과 따뜻한 한 잔으로',
            '곧바로 본론으로, 시간 낭비 없이',
            '그날 기분대로, 매일이 달라요',
        ),
        (
            '이상적인 주말 계획은…',
            '집에서 친구, 가족과 함께 여유롭게 보내기',
            '긴 하이킹이나 새로운 기술 배우기처럼 도전적인 일',
            '한 번도 가 본 적 없는 곳 탐험하기',
        ),
        (
            '도저히 거부할 수 없는 맛을 골라 보세요.',
            '캐러멜처럼 달콤하고 편안한 맛',
            '다크 초콜릿처럼 진하고 강렬한 맛',
            '나를 놀라게 하는 과일 향이나 꽃 향',
        ),
        (
            '친구들은 당신을 어떻게 표현하나요?',
            '따뜻하고 말 걸기 편한 사람',
            '자신감 있고 조금 신비로운 사람',
            '창의적이고 살짝 엉뚱한 사람',
        ),
        (
            '파티에서 당신은 아마…',
            '모두가 환영받는다고 느끼도록 챙겨요',
            '조용한 구석에서 깊은 대화를 나눠요',
            '아무도 들어 본 적 없는 게임을 시작해요',
        ),
        (
            '어떤 장소가 가장 당신다운가요?',
            '모두가 내 이름을 아는 아늑한 카페',
            '밤의 세련된 도시 루프톱',
            '알록달록한 들꽃이 가득한 정원',
        ),
        (
            '새로운 것을 시도할 때 당신은…',
            '천천히, 한 걸음씩 익숙해져요',
            '올인해요, 과감할수록 좋아요',
            '설레요, 새로운 것을 발견하는 게 가장 즐거워요',
        ),
    ],
}

RESULTS = {
    'en': [
        (
            'regular',
            'Beanie',
            'Regular Coffee',
            'Beanie is cheerful, warm, friendly, and comforting. As the regular coffee persona, Beanie represents balance, familiarity, and everyday enjoyment. Beanie is energetic and welcoming, making it the perfect companion for daily coffee drinkers.',
            'quiz/beanie-dancing.mp4',
        ),
        (
            'dark',
            'Noir',
            'Dark Coffee',
            'Noir is bold, confident, strong, and slightly mysterious. With a darker espresso-brown body and a knowing smirk, Noir embodies the intense, rich, and sophisticated character of dark coffee. Noir appeals to people who enjoy strong flavours and a more daring coffee experience.',
            'quiz/noir-dancing.mp4',
        ),
        (
            'excelsa',
            'Flora',
            'Excelsa Coffee',
            'Flora is playful, quirky, imaginative, and delightfully unique. Her colourful flowers, floating petals, and floral steam reflect Excelsa’s unusual floral tasting notes. Flora represents curiosity, individuality, and the joy of discovering something unexpected.',
            'quiz/flora-dancing.mp4',
        ),
    ],
    'id': [
        (
            'regular',
            'Beanie',
            'Kopi Reguler',
            'Beanie ceria, hangat, ramah, dan menenangkan. Sebagai persona kopi reguler, Beanie melambangkan keseimbangan, keakraban, dan kenikmatan sehari-hari. Beanie penuh energi dan bersahabat, menjadikannya teman yang sempurna bagi para penikmat kopi harian.',
            '',
        ),
        (
            'dark',
            'Noir',
            'Kopi Sangrai Gelap',
            'Noir berani, percaya diri, kuat, dan sedikit misterius. Dengan tubuh berwarna cokelat espresso yang lebih gelap dan senyum penuh arti, Noir mewujudkan karakter kopi sangrai gelap yang intens, kaya, dan berkelas. Noir cocok bagi mereka yang menyukai rasa kuat dan pengalaman kopi yang lebih berani.',
            '',
        ),
        (
            'excelsa',
            'Flora',
            'Kopi Excelsa',
            'Flora jenaka, unik, imajinatif, dan istimewa dengan caranya sendiri. Bunga-bunganya yang berwarna-warni, kelopak yang melayang, dan uap beraroma bunga mencerminkan cita rasa floral Excelsa yang tidak biasa. Flora melambangkan rasa ingin tahu, keunikan diri, dan kegembiraan menemukan sesuatu yang tak terduga.',
            '',
        ),
    ],
    'zh': [
        (
            'regular',
            'Beanie',
            '常规咖啡',
            'Beanie 开朗、温暖、友好，令人安心。作为常规咖啡的化身，Beanie 代表平衡、熟悉感和日常的享受。Beanie 充满活力、热情好客，是每天喝咖啡的人的完美伙伴。',
            '',
        ),
        (
            'dark',
            'Noir',
            '深烘咖啡',
            'Noir 大胆、自信、强烈，还带着一丝神秘。它有着更深的浓缩咖啡棕色身体和意味深长的微笑，体现了深烘咖啡浓烈、醇厚而精致的个性。Noir 吸引那些喜欢浓郁风味、追求更大胆咖啡体验的人。',
            '',
        ),
        (
            'excelsa',
            'Flora',
            'Excelsa 咖啡',
            'Flora 俏皮、古灵精怪、富有想象力，独特得令人欣喜。她色彩缤纷的花朵、飘落的花瓣和带着花香的蒸汽，展现了 Excelsa 与众不同的花香风味。Flora 代表好奇心、个性，以及发现意外惊喜的快乐。',
            '',
        ),
    ],
    'ko': [
        (
            'regular',
            'Beanie',
            '레귤러 커피',
            'Beanie는 명랑하고 따뜻하며 친근하고 편안한 존재입니다. 레귤러 커피의 페르소나인 Beanie는 균형, 익숙함, 그리고 일상의 즐거움을 상징합니다. 활기차고 다정한 Beanie는 매일 커피를 즐기는 분들에게 완벽한 동반자입니다.',
            '',
        ),
        (
            'dark',
            'Noir',
            '다크 로스트 커피',
            'Noir는 대담하고 자신감 넘치며 강렬하고, 약간 신비로운 존재입니다. 더 짙은 에스프레소 갈색의 몸과 의미심장한 미소를 지닌 Noir는 다크 로스트 커피의 강렬하고 풍부하며 세련된 개성을 담고 있습니다. Noir는 진한 맛과 더 과감한 커피 경험을 즐기는 분들에게 어울립니다.',
            '',
        ),
        (
            'excelsa',
            'Flora',
            '엑셀사 커피',
            'Flora는 장난기 많고 엉뚱하며 상상력이 풍부하고, 기분 좋게 독특한 존재입니다. 알록달록한 꽃, 흩날리는 꽃잎, 꽃향기를 머금은 김은 엑셀사의 특별한 플로럴 풍미를 보여줍니다. Flora는 호기심, 개성, 그리고 뜻밖의 무언가를 발견하는 기쁨을 상징합니다.',
            '',
        ),
    ],
}

TEXTS = {
    'en': {
        'nav_quiz': 'Personality Quiz',
        'quiz_title': 'Find Your Coffee Personality',
        'quiz_intro': 'Answer a few quick questions and find out which of our coffees matches your personality.',
        'quiz_start': 'Start the quiz',
        'quiz_progress': 'Question {n} of {total}',
        'quiz_result_eyebrow': 'Your coffee personality is',
        'quiz_order_button': 'Order on WhatsApp',
        'quiz_retake': 'Retake the quiz',
        'activities_title': 'Activities at the Farm',
        'activities_intro': 'Things you can do when you visit our plantation.',
        'activities_price_label': '{price} / minute',
        'activities_note': 'Inquiries can be made on site.',
        'activities_read_more': 'Read more…',
        'activities_close': 'Close',
    },
    'id': {
        'nav_quiz': 'Kuis Kepribadian',
        'quiz_title': 'Temukan Kepribadian Kopimu',
        'quiz_intro': 'Jawab beberapa pertanyaan singkat dan temukan kopi kami yang paling cocok dengan kepribadianmu.',
        'quiz_start': 'Mulai kuis',
        'quiz_progress': 'Pertanyaan {n} dari {total}',
        'quiz_result_eyebrow': 'Kepribadian kopimu adalah',
        'quiz_order_button': 'Pesan via WhatsApp',
        'quiz_retake': 'Ulangi kuis',
        'activities_title': 'Aktivitas di Kebun',
        'activities_intro': 'Hal-hal yang bisa Anda lakukan saat berkunjung ke kebun kami.',
        'activities_price_label': '{price} / menit',
        'activities_note': 'Pertanyaan dapat diajukan langsung di lokasi.',
        'activities_read_more': 'Baca selengkapnya…',
        'activities_close': 'Tutup',
    },
    'zh': {
        'nav_quiz': '性格测验',
        'quiz_title': '发现你的咖啡性格',
        'quiz_intro': '回答几个简单的问题，找出最适合你个性的咖啡。',
        'quiz_start': '开始测验',
        'quiz_progress': '第 {n} 题，共 {total} 题',
        'quiz_result_eyebrow': '你的咖啡性格是',
        'quiz_order_button': '通过 WhatsApp 订购',
        'quiz_retake': '重新测验',
        'activities_title': '农场活动',
        'activities_intro': '参观我们的种植园时可以体验的活动。',
        'activities_price_label': '{price} / 分钟',
        'activities_note': '如有疑问，请在现场咨询。',
        'activities_read_more': '阅读更多…',
        'activities_close': '关闭',
    },
    'ko': {
        'nav_quiz': '성격 테스트',
        'quiz_title': '나의 커피 성격 찾기',
        'quiz_intro': '간단한 질문 몇 가지에 답하고 나에게 꼭 맞는 커피를 찾아보세요.',
        'quiz_start': '퀴즈 시작',
        'quiz_progress': '{total}문항 중 {n}번째',
        'quiz_result_eyebrow': '당신의 커피 성격은',
        'quiz_order_button': 'WhatsApp으로 주문하기',
        'quiz_retake': '다시 하기',
        'activities_title': '농장 체험 활동',
        'activities_intro': '농장을 방문하면 즐길 수 있는 활동입니다.',
        'activities_price_label': '{price} / 분',
        'activities_note': '문의는 현장에서 하실 수 있습니다.',
        'activities_read_more': '더 보기…',
        'activities_close': '닫기',
    },
}

BUTTON = {'en': 'View Activities', 'id': 'Lihat Aktivitas', 'zh': '查看活动', 'ko': '체험 활동 보기'}

OLD_BUTTONS = ['WhatsApp Us', 'WhatsApp Kami', 'WhatsApp 联系我们', 'WhatsApp 문의']


def fill_content(apps, schema_editor):
    SiteText = apps.get_model("site_content", "SiteText")
    Hero = apps.get_model("site_content", "Hero")
    QuizQuestion = apps.get_model("site_content", "QuizQuestion")
    QuizResult = apps.get_model("site_content", "QuizResult")
    for language, texts in TEXTS.items():
        text = SiteText.objects.filter(language=language).first()
        if text is None:
            continue
        for field, value in texts.items():
            default = SiteText._meta.get_field(field).default
            if getattr(text, field) in ("", default):
                setattr(text, field, value)
        text.save()
        Hero.objects.filter(language=language, cta_whatsapp__in=OLD_BUTTONS).update(cta_whatsapp=BUTTON[language])
        if not QuizQuestion.objects.filter(language=language).exists():
            for order, (question, regular, dark, excelsa) in enumerate(QUESTIONS[language], 1):
                QuizQuestion.objects.create(language=language, order=order, question=question, option_regular=regular,
                                            option_dark=dark, option_excelsa=excelsa)
        if not QuizResult.objects.filter(language=language).exists():
            for order, (bean, name, coffee, description, video) in enumerate(RESULTS[language], 1):
                QuizResult.objects.create(language=language, order=order, bean=bean, name=name, coffee=coffee,
                                          description=description, video=video)


class Migration(migrations.Migration):

    dependencies = [
        ("site_content", "0012_activities_read_more"),
    ]

    operations = [
        migrations.RunPython(fill_content, migrations.RunPython.noop),
    ]
