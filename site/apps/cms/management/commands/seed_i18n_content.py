"""Preenche HomeSection/PageContent/SiteSettings.i18n com traduções do site."""

from django.core.management.base import BaseCommand

from apps.cms.models import Banner, HomeSection, PageContent, SiteSettings

# Campos traduzíveis por seção da home (chave = HomeSection.key)
HOME = {
    'hero': {
        'en': {
            'eyebrow': 'Brazilian educational innovation',
            'title': 'Every student can learn computing.',
            'subtitle': 'We turn computing education into physical, digital and sensory experiences.',
            'primary_cta_label': 'Explore our kits',
            'secondary_cta_label': 'Browse activities',
        },
        'es': {
            'eyebrow': 'Innovación educativa brasileña',
            'title': 'Todo estudiante puede aprender computación.',
            'subtitle': 'Transformamos la enseñanza de la computación en experiencias físicas, digitales y sensoriales.',
            'primary_cta_label': 'Conozca nuestros kits',
            'secondary_cta_label': 'Explore las actividades',
        },
        'fr': {
            'eyebrow': 'Innovation éducative brésilienne',
            'title': 'Chaque élève peut apprendre l’informatique.',
            'subtitle': 'Nous transformons l’enseignement de l’informatique en expériences physiques, numériques et sensorielles.',
            'primary_cta_label': 'Découvrir nos kits',
            'secondary_cta_label': 'Explorer les activités',
        },
        'ru': {
            'eyebrow': 'Бразильские образовательные инновации',
            'title': 'Каждый ученик может изучать информатику.',
            'subtitle': 'Мы превращаем обучение информатике в физический, цифровой и сенсорный опыт.',
            'primary_cta_label': 'Наши наборы',
            'secondary_cta_label': 'Активности',
        },
        'zh-hans': {
            'eyebrow': '巴西教育创新',
            'title': '每个学生都能学习计算。',
            'subtitle': '我们将计算教育转化为身体、数字与感官体验体验。',
            'primary_cta_label': '了解套件',
            'secondary_cta_label': '浏览活动',
        },
        'yrl': {
            'eyebrow': 'Brasil kuaíí inovação',
            'title': 'Yepé aprendiz uikuaá computação.',
            'subtitle': 'Yané yumunhã computação kuaíí experiência física, digital asuí sensorial upé.',
            'primary_cta_label': 'Maã yané kits',
            'secondary_cta_label': 'Maã atividade-itá',
        },
    },
    'problem': {
        'en': {
            'title': 'Computing still reaches classrooms unevenly.',
            'subtitle': 'Schools face limited labs, accessibility barriers and methods that are not inclusive enough.',
        },
        'es': {
            'title': 'La computación aún llega de forma desigual a las aulas.',
            'subtitle': 'Las escuelas enfrentan laboratorios limitados, barreras de accesibilidad y métodos poco inclusivos.',
        },
        'fr': {
            'title': 'L’informatique arrive encore de façon inégale dans les classes.',
            'subtitle': 'Les écoles font face à des labs limités, des barrières d’accessibilité et des méthodes peu inclusives.',
        },
        'ru': {
            'title': 'Информатика всё ещё неравномерно доходит до классов.',
            'subtitle': 'Школы сталкиваются с ограниченными лабораториями и барьерами доступности.',
        },
        'zh-hans': {
            'title': '计算教育仍未平等进入课堂。',
            'subtitle': '学校面临实验室不足、无障碍障碍以及包容性不足的方法。',
        },
        'yrl': {
            'title': 'Computação ti uwatá yepé sala kití yawé iwa.',
            'subtitle': 'Escola-itá uikuaá laboratório muxiĩ asuí barreiras acessibilidade.',
        },
    },
    'solution': {
        'en': {
            'title': 'Physical kits. Sensory logic. App that reads the blocks.',
            'subtitle': 'Build with your hands. The app recognizes the assembly, narrates the logic and generates Python.',
        },
        'es': {
            'title': 'Kits físicos. Lógica sensible. App que lee los bloques.',
            'subtitle': 'Monte con las manos. La app reconoce el montaje, narra la lógica y genera Python.',
        },
        'fr': {
            'title': 'Kits physiques. Logique sensible. App qui lit les blocs.',
            'subtitle': 'Construisez avec les mains. L’app reconnaît le montage, narre la logique et génère du Python.',
        },
        'ru': {
            'title': 'Физические наборы. Сенсорная логика. Приложение читает блоки.',
            'subtitle': 'Собирайте руками. Приложение распознаёт сборку, озвучивает логику и генерирует Python.',
        },
        'zh-hans': {
            'title': '实体套件。可感知的逻辑。能识别积木的应用。',
            'subtitle': '动手搭建。应用识别组装、朗读逻辑并生成 Python。',
        },
        'yrl': {
            'title': 'Kits físicos. Lógica sensível. App umũã bloco-itá.',
            'subtitle': 'Yumunhã pó irũ. App umũã montagem, unheẽ lógica asuí umũã Python.',
        },
    },
    'kits': {
        'en': {
            'title': 'One journey. Endless discoveries.',
            'subtitle': 'A family of kits that follows the student — from the first tactile contact to programming.',
        },
        'es': {
            'title': 'Un recorrido. Infinitos descubrimientos.',
            'subtitle': 'Una familia de kits para acompañar la evolución del estudiante — del primer contacto táctil a la programación.',
        },
        'fr': {
            'title': 'Un parcours. Des découvertes sans fin.',
            'subtitle': 'Une famille de kits pour accompagner l’élève — du premier contact tactile à la programmation.',
        },
        'ru': {
            'title': 'Один путь. Бесконечные открытия.',
            'subtitle': 'Семейство наборов сопровождает ученика — от первого тактильного контакта до программирования.',
        },
        'zh-hans': {
            'title': '一段旅程，无限发现。',
            'subtitle': '一套跟随学生成长的套件——从第一次触觉接触到编程。',
        },
        'yrl': {
            'title': 'Yepé journey. Siía discovery.',
            'subtitle': 'Kits família upuraki aprendiz irũ — yuíri toque kití programación.',
        },
    },
    'learning': {
        'en': {
            'title': 'Logic starts in the hands.',
            'subtitle': 'Seven phases in three tempos: explore, build and create. From touch to code.',
        },
        'es': {
            'title': 'La lógica empieza en las manos.',
            'subtitle': 'Siete fases en tres tiempos: explorar, construir y crear. Del toque al código.',
        },
        'fr': {
            'title': 'La logique commence dans les mains.',
            'subtitle': 'Sept phases en trois temps : explorer, construire et créer. Du toucher au code.',
        },
        'ru': {
            'title': 'Логика начинается в руках.',
            'subtitle': 'Семь фаз в три этапа: исследовать, строить и создавать. От касания к коду.',
        },
        'zh-hans': {
            'title': '逻辑从双手开始。',
            'subtitle': '七个阶段、三个节奏：探索、构建与创造。从触摸到代码。',
        },
        'yrl': {
            'title': 'Lógica yuíri pó-itá upé.',
            'subtitle': 'Sete fase: explorar, construir asuí criar. Toque kití código.',
        },
    },
    'inclusion': {
        'en': {
            'title': 'The same challenge. Different ways to interact.',
            'subtitle': 'Blind, low-vision and sighted students explore logic through distinct sensory paths in a shared experience.',
        },
        'es': {
            'title': 'El mismo desafío. Distintas formas de interactuar.',
            'subtitle': 'Estudiantes ciegos, con baja visión y no ciegos exploran la lógica por caminos sensoriales distintos, en una experiencia compartida.',
        },
        'fr': {
            'title': 'Le même défi. Différentes façons d’interagir.',
            'subtitle': 'Élèves aveugles, malvoyants et voyants explorent la logique par des chemins sensoriels distincts, dans une expérience partagée.',
        },
        'ru': {
            'title': 'Одна задача. Разные способы взаимодействия.',
            'subtitle': 'Слепые, слабовидящие и зрячие ученики исследуют логику разными сенсорными путями в общем опыте.',
        },
        'zh-hans': {
            'title': '同样的挑战，不同的互动方式。',
            'subtitle': '盲生、低视力和明眼学生通过不同感官路径探索逻辑，共享同一体验。',
        },
        'yrl': {
            'title': 'Yepé desafio. Amũ forma-itá yumunhã.',
            'subtitle': 'Aprendiz-itá cego, baixa visão asuí vidente uikuaá lógica caminho sensorial amũ irũ.',
        },
    },
    'bncc': {
        'en': {
            'title': 'Traceable curriculum alignment.',
            'subtitle': 'Reference: BNCC Computing complement (CNE/CEB Resolution 1/2022). Alignment is pedagogical — not MEC certification.',
        },
        'es': {
            'title': 'Alineación curricular rastreable.',
            'subtitle': 'Referencia: complemento de Computación a la BNCC (Resolución CNE/CEB nº 1/2022). No es certificación del MEC.',
        },
        'fr': {
            'title': 'Alignement curriculaire traçable.',
            'subtitle': 'Référence : complément Informatique à la BNCC (résolution CNE/CEB 1/2022). Pas une certification MEC.',
        },
        'ru': {
            'title': 'Прослеживаемое соответствие учебной программе.',
            'subtitle': 'Справка: дополнение по информатике к BNCC. Это педагогическое соответствие, не сертификация MEC.',
        },
        'zh-hans': {
            'title': '可追溯的课程对齐。',
            'subtitle': '参考：BNCC 计算补充。属教学对齐，并非 MEC 认证。',
        },
        'yrl': {
            'title': 'BNCC alinhamento.',
            'subtitle': 'Referência BNCC Computação. Alinhamento pedagógico — ti certificação MEC.',
        },
    },
    'science': {
        'en': {
            'title': 'Innovation born in a public school.',
            'subtitle': 'From Garanhuns/PE public education to a Brazilian EdTech — with awards and national recognition.',
        },
        'es': {
            'title': 'Innovación que nace en la escuela pública.',
            'subtitle': 'De la educación pública de Garanhuns/PE a una EdTech brasileña — con premios y reconocimiento nacional.',
        },
        'fr': {
            'title': 'Une innovation née dans l’école publique.',
            'subtitle': 'De l’école publique de Garanhuns/PE à une EdTech brésilienne — avec prix et reconnaissance nationale.',
        },
        'ru': {
            'title': 'Инновация, рождённая в государственной школе.',
            'subtitle': 'От государственной школы Garanhuns/PE к бразильской EdTech — с наградами и признанием.',
        },
        'zh-hans': {
            'title': '诞生于公立学校的创新。',
            'subtitle': '从伯南布哥公立教育走向巴西教育科技——兼具奖项与全国认可。',
        },
        'yrl': {
            'title': 'Inovação yuíri escola pública upé.',
            'subtitle': 'Garanhuns/PE kití Brasil EdTech — prêmio-itá irũ.',
        },
    },
    'activities': {
        'en': {
            'title': 'Activities to try and share.',
            'subtitle': 'Lesson plans, challenges and guides to bring computational thinking into the classroom.',
        },
        'es': {
            'title': 'Actividades para experimentar y compartir.',
            'subtitle': 'Planes de clase, desafíos y guías para llevar el pensamiento computacional al aula.',
        },
        'fr': {
            'title': 'Des activités à essayer et à partager.',
            'subtitle': 'Plans de cours, défis et guides pour amener la pensée informatique en classe.',
        },
        'ru': {
            'title': 'Активности, чтобы пробовать и делиться.',
            'subtitle': 'Планы уроков, задачи и маршруты для вычислительного мышления в классе.',
        },
        'zh-hans': {
            'title': '可尝试、可分享的活动。',
            'subtitle': '教案、挑战与指南，把计算思维带进课堂。',
        },
        'yrl': {
            'title': 'Atividade-itá yumunhã asuí yumundú.',
            'subtitle': 'Plano-itá, desafio-itá asuí roteiro pensamento computacional sala kití.',
        },
    },
}

PAGES = {
    'contato': {
        'en': {
            'eyebrow': 'Sales',
            'title': 'Talk to BrailleCode',
            'lead': 'Chat on WhatsApp or send an institutional request. We do not collect student data.',
        },
        'es': {
            'eyebrow': 'Comercial',
            'title': 'Hable con BrailleCode',
            'lead': 'Hable por WhatsApp o envíe una solicitud institucional. No recopilamos datos de estudiantes.',
        },
        'fr': {
            'eyebrow': 'Commercial',
            'title': 'Parlez à BrailleCode',
            'lead': 'Discutez sur WhatsApp ou envoyez une demande institutionnelle. Nous ne collectons pas de données d’élèves.',
        },
        'ru': {
            'eyebrow': 'Коммерция',
            'title': 'Свяжитесь с BrailleCode',
            'lead': 'Напишите в WhatsApp или отправьте институциональный запрос. Мы не собираем данные учеников.',
        },
        'zh-hans': {
            'eyebrow': '商务',
            'title': '联系 BrailleCode',
            'lead': '通过 WhatsApp 联系或提交机构申请。我们不收集学生数据。',
        },
        'yrl': {
            'eyebrow': 'Komersa',
            'title': 'Nheenú BrailleCode irũ',
            'lead': 'Nheenú WhatsApp rupi térã mundú pedido institucional. Ti yané yumunhã aprendiz-itá dados.',
        },
    },
}

SETTINGS = {
    'en': {
        'tagline': 'Every student can learn computing.',
        'support_sentence': (
            'We turn computing education into physical, digital and sensory experiences, '
            'creating new learning possibilities for everyone.'
        ),
        'footer_text': 'Inclusive educational technology · Pernambuco, Brazil',
        'privacy_summary': (
            'We only collect institutional data needed to respond to commercial interest. '
            'We do not collect student personal data, diagnoses or health information.'
        ),
    },
    'es': {
        'tagline': 'Todo estudiante puede aprender computación.',
        'support_sentence': (
            'Transformamos la enseñanza de la computación en experiencias físicas, digitales y sensoriales.'
        ),
        'footer_text': 'Tecnología educativa inclusiva · Pernambuco, Brasil',
        'privacy_summary': (
            'Recopilamos solo datos institucionales necesarios para responder el interés comercial. '
            'No recopilamos datos personales de estudiantes.'
        ),
    },
    'fr': {
        'tagline': 'Chaque élève peut apprendre l’informatique.',
        'support_sentence': (
            'Nous transformons l’enseignement de l’informatique en expériences physiques, numériques et sensorielles.'
        ),
        'footer_text': 'Technologie éducative inclusive · Pernambuco, Brésil',
        'privacy_summary': (
            'Nous collectons uniquement des données institutionnelles nécessaires. '
            'Nous ne collectons pas de données personnelles d’élèves.'
        ),
    },
    'ru': {
        'tagline': 'Каждый ученик может изучать информатику.',
        'support_sentence': (
            'Мы превращаем обучение информатике в физический, цифровой и сенсорный опыт.'
        ),
        'footer_text': 'Инклюзивные образовательные технологии · Пернамбуку, Бразилия',
        'privacy_summary': (
            'Мы собираем только институциональные данные. Мы не собираем персональные данные учеников.'
        ),
    },
    'zh-hans': {
        'tagline': '每个学生都能学习计算。',
        'support_sentence': '我们将计算教育转化为身体、数字与感官体验体验。',
        'footer_text': '包容性教育科技 · 巴西伯南布哥',
        'privacy_summary': '我们仅收集机构数据，不收集学生个人数据。',
    },
    'yrl': {
        'tagline': 'Yepé aprendiz uikuaá computação.',
        'support_sentence': 'Yané yumunhã computação kuaíí experiência física, digital asuí sensorial upé.',
        'footer_text': 'Tecnologia educacional inclusiva · Pernambuco, Brasil',
        'privacy_summary': 'Yané yumunhã institución dados. Ti yané yumunhã aprendiz-itá dados.',
    },
}


class Command(BaseCommand):
    help = 'Grava traduções i18n (JSON) no CMS para a home, contato e configurações.'

    def handle(self, *args, **options):
        updated = 0
        for key, langs in HOME.items():
            section = HomeSection.objects.filter(key=key).first()
            if not section:
                continue
            data = dict(section.i18n or {})
            data.update(langs)
            section.i18n = data
            section.save(update_fields=['i18n', 'updated_at'] if hasattr(section, 'updated_at') else ['i18n'])
            updated += 1
            self.stdout.write(f'HomeSection:{key}')

        for slug, langs in PAGES.items():
            page = PageContent.objects.filter(slug=slug).first()
            if not page:
                continue
            data = dict(page.i18n or {})
            data.update(langs)
            page.i18n = data
            page.save(update_fields=['i18n'])
            updated += 1
            self.stdout.write(f'PageContent:{slug}')

        settings_obj = SiteSettings.load()
        data = dict(settings_obj.i18n or {})
        data.update(SETTINGS)
        settings_obj.i18n = data
        settings_obj.save(update_fields=['i18n'])
        updated += 1
        self.stdout.write('SiteSettings')

        for banner in Banner.objects.all()[:5]:
            if banner.i18n:
                continue
            banner.i18n = {
                'en': {
                    'title': banner.title,
                    'subtitle': banner.subtitle,
                    'cta_label': banner.cta_label or 'Learn more →',
                }
            }
            # Better English for the common award banner if Portuguese
            if 'escola pública' in (banner.title or '').lower() or 'pernambucana' in (banner.title or '').lower():
                banner.i18n['en'] = {
                    'title': 'From Pernambuco public school to Brazil.',
                    'subtitle': '1st place UPE Ideathon (2025) · Ciência Jovem 2026 · from Pernambuco to Brazil.',
                    'cta_label': 'Our story →',
                }
                banner.i18n['es'] = {
                    'title': 'De la escuela pública de Pernambuco a Brasil.',
                    'subtitle': '1.er lugar Ideathon UPE (2025) · Ciência Jovem 2026.',
                    'cta_label': 'Nuestra historia →',
                }
            banner.save(update_fields=['i18n'])
            updated += 1

        self.stdout.write(self.style.SUCCESS(f'seed_i18n_content OK ({updated} registros)'))
