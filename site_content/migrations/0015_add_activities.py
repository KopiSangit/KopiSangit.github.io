from django.db import migrations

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


def add_activities(apps, schema_editor):
    SiteText = apps.get_model("site_content", "SiteText")
    Activity = apps.get_model("site_content", "Activity")
    for language, activities in ACTIVITIES.items():
        if not SiteText.objects.filter(language=language).exists():
            continue
        if Activity.objects.filter(language=language).exists():
            continue
        for order, (title, price, description) in enumerate(activities, 1):
            Activity.objects.create(language=language, order=order, title=title, price=price, description=description)


class Migration(migrations.Migration):

    dependencies = [
        ("site_content", "0014_activity_price_text"),
    ]

    operations = [
        migrations.RunPython(add_activities, migrations.RunPython.noop),
    ]
