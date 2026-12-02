"""Popula conteúdos demonstrativos institucionais (idempotente)."""

from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.academy.models import Activity, MiniVideo, VideoCategory
from apps.catalog.models import Kit, LearningPhase, ProductLine
from apps.cms.models import (
    Banner,
    CTABlock,
    FAQ,
    HomeSection,
    MediaAsset,
    PageContent,
    SiteSettings,
)
from apps.core.context_processors import APP_SHOWCASE_DEFAULTS
from apps.curriculum.models import (
    CurriculumAxis,
    PedagogicalLink,
    SchoolStage,
    SchoolYear,
    Skill,
)
from apps.institutional.models import (
    Award,
    Event,
    InstitutionalValue,
    MissionVision,
)


PUBLISHED = 'published'


class Command(BaseCommand):
    help = 'Popula o banco com conteúdos demonstrativos da fase S01 (idempotente).'

    def handle(self, *args, **options):
        SiteSettings.load()
        self._pages()
        self._home()
        self._app_media()
        self._catalog()
        self._curriculum()
        self._academy()
        self._institutional()
        self._faqs_ctas()
        # Traduções CMS (home/contato/settings) para o seletor de idioma
        from django.core.management import call_command

        call_command('seed_i18n_content')
        self.stdout.write(self.style.SUCCESS('seed_demo concluído com sucesso.'))

    def _upsert(self, model, lookup, defaults):
        obj, created = model.objects.update_or_create(defaults=defaults, **lookup)
        return obj, created

    def _app_media(self):
        """Garante as 3 telas do app no painel (Mídias), com arquivo padrão já ligado."""
        static_root = Path(__file__).resolve().parents[4] / 'static'
        for i, shot in enumerate(APP_SHOWCASE_DEFAULTS, start=1):
            asset, _ = MediaAsset.objects.get_or_create(
                slot_key=shot['slot'],
                defaults={
                    'title': shot['title'],
                    'media_type': MediaAsset.MediaType.IMAGE,
                    'alt_text': shot['alt'],
                    'caption': shot['caption'],
                    'is_ready': True,
                    'status': PUBLISHED,
                    'sort_order': i,
                    'published_at': timezone.now(),
                },
            )
            changed = False
            if asset.title != shot['title'] and not asset.file:
                asset.title = shot['title']
                changed = True
            if not asset.caption:
                asset.caption = shot['caption']
                changed = True
            if not asset.alt_text:
                asset.alt_text = shot['alt']
                changed = True
            if asset.status != PUBLISHED:
                asset.status = PUBLISHED
                asset.published_at = timezone.now()
                changed = True
            if not asset.is_ready:
                asset.is_ready = True
                changed = True
            if not asset.file:
                src = static_root / shot['static']
                if src.exists():
                    with src.open('rb') as fh:
                        asset.file.save(src.name, File(fh), save=False)
                    changed = True
            if changed:
                asset.sort_order = i
                asset.media_type = MediaAsset.MediaType.IMAGE
                asset.save()

    def _pages(self):
        pages = [
            ('nossos-kits', 'Nossos kits', 'Catálogo', 'Família de kits físicos para computação inclusiva.'),
            ('como-funciona', 'Como funciona', 'Metodologia', 'Do toque à interpretação da lógica.'),
            ('jornada-de-aprendizagem', 'Jornada de aprendizagem', 'Progressão', 'Do descobrir ao criar.'),
            ('academy', 'BrailleCode Academy', 'Biblioteca', 'Atividades práticas e mini vídeos educacionais.'),
            ('bncc-computacao', 'BNCC Computação', 'Currículo', 'Alinhamento rastreável com kits físicos, Braille e exemplos concretos para redes de ensino.'),
            ('computacao-desplugada', 'Computação desplugada', 'Infraestrutura', 'Comece sem laboratório.'),
            ('educacao-inclusiva', 'Educação inclusiva', 'Acessibilidade', 'Experiências compartilhadas.'),
            ('para-educadores', 'Para educadores', 'Docência', 'Planos, metodologias e orientações.'),
            (
                'para-escolas-e-governos',
                'Para escolas e governos',
                'Soluções institucionais',
                'Propostas para gestores, secretarias municipais e estaduais, redes de ensino e programas de inclusão — com kits físicos, Braille, aplicativo e rastreabilidade à BNCC.',
            ),
            ('ciencia-e-inovacao', 'Ciência e inovação', 'Pesquisa', 'Da concepção na escola pública à atuação em educação e educação assistiva.'),
            ('quem-somos', 'Quem somos', 'Institucional', 'Missão, visão e valores da BrailleCode.'),
            ('contato', 'Fale com a BrailleCode', 'Comercial', 'Converse agora pelo WhatsApp ou envie uma solicitação institucional.'),
            ('privacidade', 'Privacidade', 'Proteção de dados', 'Aviso sobre dados institucionais coletados.'),
            ('demonstracoes', 'Demonstrações', 'Tecnologia', 'Blocos físicos com Braille formando algoritmos em movimento.'),
            (
                'aplicativo',
                'Digitalizar a lógica. Gerar Python.',
                'Aplicativo BrailleCode',
                'Orientação por áudio, leitura dos blocos físicos, narração da lógica e geração de código Python.',
            ),
        ]
        for slug, title, eyebrow, lead in pages:
            self._upsert(
                PageContent,
                {'slug': slug},
                {
                    'title': title,
                    'eyebrow': eyebrow,
                    'lead': lead,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )

        # Texto institucional / governamental (aparece em /para-escolas-e-governos/).
        self._upsert(
            PageContent,
            {'slug': 'para-escolas-e-governos'},
            {
                'title': 'Para escolas e governos',
                'eyebrow': 'Soluções institucionais',
                'lead': (
                    'Propostas para gestores, secretarias municipais e estaduais, redes de ensino '
                    'e programas de inclusão — com kits físicos, Braille, aplicativo e rastreabilidade à BNCC.'
                ),
                'body': (
                    'A BrailleCode foi pensada para a esfera pública e para redes de ensino que precisam '
                    'de computação inclusiva com evidência pedagógica.\n\n'
                    'Gestores e secretarias encontram um percurso completo: kits físicos com Braille, '
                    'formação docente, atividades alinhadas à BNCC Computação e o aplicativo que lê a '
                    'montagem, narra a lógica e gera Python — demonstrável em visita institucional.\n\n'
                    'Não há compra direta pelo site. Geramos protocolo comercial, proposta e acompanhamento '
                    'para piloto e escala na rede. Também dialogamos com órgãos e programas de governo '
                    'interessados em inclusão e educação digital, com origem na escola pública de Garanhuns/PE '
                    'e reconhecimento no Ideathon da UPE e na Ciência Jovem.'
                ),
                'status': PUBLISHED,
                'published_at': timezone.now(),
            },
        )

    def _home(self):
        sections = [
            ('hero', 'Todo estudante pode aprender computação.', 'Transformamos o ensino de computação em experiências físicas, digitais e sensoriais.', 'Inovação educacional brasileira', 'Conheça nossos kits', '/kits/', 'Explore as atividades', '/academy/', 1),
            ('problem', 'Computação ainda chega de forma desigual.', 'Escolas enfrentam barreiras de infraestrutura e acessibilidade.', 'O desafio', '', '', '', '', 2),
            ('solution', 'Kits físicos. Lógica sensível. Aplicativo que lê os blocos.', 'Monte com as mãos. O app reconhece a montagem, narra a lógica e gera Python.', 'A solução', 'Conhecer o aplicativo', '/aplicativo/', 'Como funciona', '/como-funciona/', 3),
            ('kits', 'Uma jornada. Infinitas descobertas.', 'Família de kits para acompanhar a evolução do estudante — do primeiro contato tátil à programação.', 'Nossos kits', '', '', '', '', 4),
            ('learning', 'A lógica começa nas mãos.', 'Da exploração física à programação digital.', 'Jornada', '', '', '', '', 5),
            ('inclusion', 'O mesmo desafio. Diferentes formas de interagir.', 'Toque, visão, áudio e colaboração em experiências compartilhadas.', 'Inclusão', '', '', '', '', 6),
            ('bncc', 'Alinhamento curricular rastreável.', 'Referência ao complemento de Computação à BNCC, sem alegar homologação MEC.', 'BNCC', '', '', '', '', 7),
            ('science', 'Inovação que nasce na escola pública.', 'De Garanhuns/PE para o Brasil.', 'Ciência', '', '', '', '', 8),
            ('activities', 'Atividades para experimentar e compartilhar.', 'Biblioteca pedagógica da BrailleCode Academy.', 'Academy', '', '', '', '', 9),
            ('cta', 'Leve a BrailleCode para sua escola.', 'Solicite demonstração ou converse com a equipe.', 'Conversão', 'Solicite uma demonstração', '/contato/?objective=demo', '', '', 10),
        ]
        for key, title, subtitle, eyebrow, p_label, p_url, s_label, s_url, order in sections:
            self._upsert(
                HomeSection,
                {'key': key},
                {
                    'title': title,
                    'subtitle': subtitle,
                    'eyebrow': eyebrow,
                    'primary_cta_label': p_label,
                    'primary_cta_url': p_url,
                    'secondary_cta_label': s_label,
                    'secondary_cta_url': s_url,
                    'sort_order': order,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )

        self._upsert(
            Banner,
            {'title': 'Da escola pública pernambucana para o Brasil.'},
            {
                'subtitle': '1º lugar no Ideathon da UPE (2025) · Ciência Jovem 2026 · de Pernambuco para o Brasil.',
                'cta_label': 'Conheça nossa história →',
                'cta_url': '/ciencia-e-inovacao/',
                'tone': 'award',
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )

    def _catalog(self):
        phases_data = [
            (1, 'Descobrir', 'Padrões e formas', True, ''),
            (2, 'Sequenciar', 'Algoritmos', True, ''),
            (3, 'Resolver', 'Variáveis', True, ''),
            (4, 'Decidir', 'Condições', True, ''),
            (5, 'Automatizar', 'Repetições', True, ''),
            (6, 'Programar', 'Código digital', True, ''),
            (7, 'Criar', 'Projetos autorais', True, ''),
        ]
        phases = []
        for order, name, focus, available, note in phases_data:
            phase, _ = self._upsert(
                LearningPhase,
                {'slug': name.lower()},
                {
                    'name': name,
                    'focus': focus,
                    'description': f'Fase "{name}" da jornada BrailleCode.',
                    'is_available_now': available,
                    'future_note': note,
                    'sort_order': order,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            phases.append(phase)

        kit_profiles = {
            'braillecode-start': {
                'name': 'BrailleCode Start',
                'color': '#ffe18a',
                'icons': '●,■',
                'research': False,
                'order': 1,
                'summary': 'Porta de entrada: padrões, classificação e primeiras sequências com Braille.',
                'cstatus': Kit.CommercialStatus.AVAILABLE,
                'highlight': False,
                'audience': 'Anos iniciais; sala regular e AEE; educadores iniciantes na computação inclusiva',
                'education_stage': 'Ensino Fundamental — Anos iniciais',
                'usage_modality': 'Desplugada',
                'description': (
                    'O BrailleCode Start é o kit de entrada da família. Com blocos de formas, padrões e '
                    'sequências cotidianas, a turma descobre o pensamento computacional sem precisar de '
                    'laboratório. Ideal para secretarias que querem um piloto rápido, inclusivo e barato '
                    'de infraestrutura.\n\n'
                    'Cada peça traz identificação tátil e Braille, permitindo que estudantes cegos, com '
                    'baixa visão e videntes compartilhem a mesma missão.'
                ),
                'objectives': (
                    'Reconhecer padrões e classificar elementos\n'
                    'Montar primeiras sequências com propósito\n'
                    'Incluir diferentes perfis sensoriais na mesma atividade\n'
                    'Preparar a turma para o kit Logic'
                ),
                'accessibility': (
                    'Braille e relevo nas peças\n'
                    'Alto contraste e símbolos ampliados\n'
                    'Descrição oral guiada pelo professor\n'
                    'Trabalho em duplas mistas'
                ),
                'phases': 3,
            },
            'braillecode-logic': {
                'name': 'BrailleCode Logic',
                'color': '#c5d8ff',
                'icons': 'SE,→',
                'research': False,
                'order': 2,
                'summary': 'Kit principal: algoritmos físicos, atribuições, comparações e decisões SE/SENÃO.',
                'cstatus': Kit.CommercialStatus.AVAILABLE,
                'highlight': True,
                'audience': 'Anos iniciais e finais; AEE; formação de professores; redes de ensino',
                'education_stage': 'Ensino Fundamental — Anos iniciais e finais',
                'usage_modality': 'Desplugada / Híbrida',
                'description': (
                    'O BrailleCode Logic é o coração da proposta comercial. Blocos físicos com Braille '
                    'representam início, ações, atribuições, condições e fim. A turma programa com as mãos '
                    'e, quando houver dispositivo compatível, a montagem pode ser lida pelo ecossistema '
                    'digital da solução.\n\n'
                    'Para governo e redes: é o kit de demonstração institucional — mostra BNCC, inclusão '
                    'e produto tangível em uma única mesa.'
                ),
                'objectives': (
                    'Construir algoritmos concretos com blocos\n'
                    'Compreender atribuição e comparação de valores\n'
                    'Percorrer caminhos SE e SENÃO\n'
                    'Depurar erros mudando a ordem das peças'
                ),
                'accessibility': (
                    'Células Braille nos blocos de comando\n'
                    'Texturas distintas para SE e SENÃO\n'
                    'Narração da lógica no ecossistema digital\n'
                    'Colaboração tátil e visual no mesmo desafio'
                ),
                'phases': 5,
            },
            'braillecode-access': {
                'name': 'BrailleCode Access',
                'color': '#b8ead6',
                'icons': '⠃,Aa',
                'research': False,
                'order': 3,
                'summary': 'Ampliação tátil, visual e sonora para fortalecer a educação assistiva.',
                'cstatus': Kit.CommercialStatus.AVAILABLE,
                'highlight': False,
                'audience': 'AEE, salas de recursos e escolas com foco em educação assistiva',
                'education_stage': 'Educação básica — atendimento educacional especializado',
                'usage_modality': 'Desplugada / Híbrida',
                'description': (
                    'O BrailleCode Access amplia os recursos sensoriais da família: mais contraste, '
                    'mais textura, mais apoio sonoro. Foi pensado para programas de inclusão que '
                    'precisam do mesmo desafio pedagógico com caminhos sensoriais reforçados.\n\n'
                    'Não substitui intérprete ou profissionais especializados — complementa a aula '
                    'com material manipulável acessível.'
                ),
                'objectives': (
                    'Ampliar canais sensoriais da mesma missão\n'
                    'Facilitar participação de estudantes com deficiência visual\n'
                    'Apoiar o AEE com materiais concretos\n'
                    'Manter a colaboração entre perfis diferentes'
                ),
                'accessibility': (
                    'Braille reforçado e alto relevo\n'
                    'Alto contraste e símbolos grandes\n'
                    'Sugestões de apoio sonoro\n'
                    'Checklist de acessibilidade da aula'
                ),
                'phases': 4,
            },
            'braillecode-advanced': {
                'name': 'BrailleCode Advanced',
                'color': '#ffd0ab',
                'icons': '{},Py',
                'research': False,
                'order': 4,
                'summary': 'Ponte entre a montagem física e a representação em código digital.',
                'cstatus': Kit.CommercialStatus.AVAILABLE,
                'highlight': False,
                'audience': 'Anos finais e Ensino Médio; clubes de robótica; formação avançada',
                'education_stage': 'Ensino Fundamental — Anos finais e Ensino Médio',
                'usage_modality': 'Híbrida / Digital integrada',
                'description': (
                    'O BrailleCode Advanced fecha o ciclo do concreto ao simbólico. Depois de montar '
                    'a lógica com as peças, a turma compara a representação digital gerada no '
                    'ecossistema — sem expor a tecnologia proprietária como download público.\n\n'
                    'Indicado para redes que já passaram pelo Logic e querem projetos autorais.'
                ),
                'objectives': (
                    'Traduzir algoritmo físico em representação digital\n'
                    'Comparar intenção e resultado\n'
                    'Desenvolver projetos autorais em grupo\n'
                    'Fortalecer a linguagem de programação com base tátil'
                ),
                'accessibility': (
                    'Narração da representação digital\n'
                    'Revisão oral da montagem\n'
                    'Blocos ainda disponíveis para consulta tátil\n'
                    'Trabalho colaborativo com papéis claros'
                ),
                'phases': 6,
            },
            'braillecode-neuro': {
                'name': 'BrailleCode Neuro',
                'color': '#ddd0ff',
                'icons': '1,2',
                'research': True,
                'order': 5,
                'summary': 'Percursos sensoriais graduais e previsíveis, em parceria com especialistas.',
                'cstatus': Kit.CommercialStatus.RESEARCH,
                'highlight': False,
                'audience': 'Escolas e especialistas em educação inclusiva',
                'education_stage': 'Educação básica — percursos sensoriais',
                'usage_modality': 'Desplugada',
                'description': (
                    'O BrailleCode Neuro oferece experiências estruturadas e graduais, '
                    'pensadas com especialistas para diferentes ritmos de aprendizagem. '
                    'O foco é a participação escolar inclusiva — não o uso clínico ou terapêutico.\n\n'
                    'Instituições e universidades podem conversar sobre projetos-piloto pedagógicos.'
                ),
                'objectives': (
                    'Oferecer sequências estruturadas e graduais\n'
                    'Apoiar ritmos diferentes na mesma missão\n'
                    'Fortalecer a parceria entre escola e especialistas'
                ),
                'accessibility': (
                    'Sequências previsíveis\n'
                    'Personalização sensorial com orientação pedagógica\n'
                    'Participação compartilhada na turma'
                ),
                'phases': 2,
            },
        }
        for slug, data in kit_profiles.items():
            line, _ = self._upsert(
                ProductLine,
                {'slug': slug},
                {
                    'name': data['name'],
                    'short_description': data['summary'],
                    'description': data['description'],
                    'accent_color': data['color'],
                    'icon_labels': data['icons'],
                    'is_research_line': data['research'],
                    'sort_order': data['order'],
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            kit, _ = self._upsert(
                Kit,
                {'slug': slug},
                {
                    'product_line': line,
                    'name': data['name'],
                    'summary': data['summary'],
                    'description': data['description'],
                    'audience': data['audience'],
                    'education_stage': data['education_stage'],
                    'objectives': data['objectives'],
                    'accessibility_features': data['accessibility'],
                    'usage_modality': data['usage_modality'],
                    'commercial_status': data['cstatus'],
                    'highlight_existing': data['highlight'],
                    'accent_color': data['color'],
                    'interest_cta_label': 'Solicitar para a rede',
                    'sort_order': data['order'],
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            kit.learning_phases.set(phases[: data['phases']])

    def _curriculum(self):
        stage, _ = self._upsert(
            SchoolStage,
            {'name': 'Ensino Fundamental — Anos iniciais'},
            {'code': 'EF-AI', 'sort_order': 1, 'status': PUBLISHED, 'published_at': timezone.now()},
        )
        year, _ = self._upsert(
            SchoolYear,
            {'stage': stage, 'name': '1º ano'},
            {'code': 'EF01', 'sort_order': 1, 'status': PUBLISHED, 'published_at': timezone.now()},
        )
        self._upsert(
            SchoolStage,
            {'name': 'Ensino Fundamental — Anos finais'},
            {'code': 'EF-AF', 'sort_order': 2, 'status': PUBLISHED, 'published_at': timezone.now()},
        )
        self._upsert(
            SchoolStage,
            {'name': 'Ensino Médio'},
            {'code': 'EM', 'sort_order': 3, 'status': PUBLISHED, 'published_at': timezone.now()},
        )

        axes = [
            ('Pensamento computacional', 'Sequências, algoritmos, padrões e resolução de problemas.', 'Foco inicial dos kits', 1),
            ('Mundo digital', 'Representação de informações e relação entre o físico e o digital.', 'Conexão entre montagem e representação digital', 2),
            ('Cultura digital', 'Colaboração, participação e uso responsável da tecnologia.', 'Trabalho em grupo e cidadania digital', 3),
        ]
        axis_objs = {}
        for name, desc, focus, order in axes:
            obj, _ = self._upsert(
                CurriculumAxis,
                {'name': name},
                {
                    'description': desc,
                    'focus_note': focus,
                    'sort_order': order,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            axis_objs[name] = obj

        # Apenas habilidades com texto oficial verificado (anexo Parecer CNE/CEB 2/2022).
        skills = [
            ('EF01CO01', 'Organizar objetos físicos ou digitais considerando diferentes características para esta organização, explicitando semelhanças (padrões) e diferenças.', 'Organização de objetos', 'Pensamento computacional'),
            ('EF01CO02', 'Identificar e seguir sequências de passos aplicados no dia a dia para resolver problemas.', 'Conceituação de Algoritmos', 'Pensamento computacional'),
            ('EF01CO03', "Reorganizar e criar sequências de passos em meios físicos ou digitais, relacionando essas sequências à palavra 'Algoritmos'.", 'Conceituação de Algoritmos', 'Pensamento computacional'),
            ('EF01CO04', 'Reconhecer o que é a informação, que ela pode ser armazenada, transmitida como mensagem por diversos meios e descrita em várias linguagens.', 'Codificação da informação', 'Mundo digital'),
            ('EF01CO05', 'Representar informação usando diferentes codificações.', 'Codificação da informação', 'Mundo digital'),
        ]
        for code, description, knowledge, axis_name in skills:
            self._upsert(
                Skill,
                {'code': code},
                {
                    'description': description,
                    'knowledge_object': knowledge,
                    'year': year,
                    'axis': axis_objs[axis_name],
                    'verification_status': Skill.VerificationStatus.VERIFIED,
                    'official_source': 'Anexo ao Parecer CNE/CEB nº 2/2022',
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )

    def _academy(self):
        categories = [
            'Conheça as peças',
            'Meu primeiro algoritmo',
            'Variáveis',
            'Condições',
            'Digitalização',
            'Narração da lógica',
            'Atividades em dupla',
            'Orientações para professores',
        ]
        for i, name in enumerate(categories, start=1):
            cat, _ = self._upsert(
                VideoCategory,
                {'slug': name.lower().replace(' ', '-')},
                {
                    'name': name,
                    'description': f'Categoria audiovisual: {name}.',
                    'sort_order': i,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            # Vídeos sem mídia ficam em rascunho — não aparecem como "pendentes" no site.
            self._upsert(
                MiniVideo,
                {'slug': f'roteiro-{cat.slug}'},
                {
                    'category': cat,
                    'title': f'{name}',
                    'summary': f'Material audiovisual da categoria {name}.',
                    'is_media_ready': False,
                    'script_notes': '',
                    'status': 'draft',
                    'sort_order': i,
                },
            )

        stage = SchoolStage.objects.filter(name__icontains='Anos iniciais').first()
        year = SchoolYear.objects.filter(name='1º ano').first()
        kit_logic = Kit.objects.filter(slug='braillecode-logic').first()
        kit_start = Kit.objects.filter(slug='braillecode-start').first()
        phase_seq = LearningPhase.objects.filter(slug='sequenciar').first()
        phase_dec = LearningPhase.objects.filter(slug='decidir').first()
        phase_res = LearningPhase.objects.filter(slug='resolver').first()
        axis_pc = CurriculumAxis.objects.filter(name='Pensamento computacional').first()
        skill_02 = Skill.objects.filter(code='EF01CO02').first()
        skill_03 = Skill.objects.filter(code='EF01CO03').first()

        phase_disc = LearningPhase.objects.filter(slug='descobrir').first()
        phase_prog = LearningPhase.objects.filter(slug='programar').first()
        phase_auto = LearningPhase.objects.filter(slug='automatizar').first()
        kit_access = Kit.objects.filter(slug='braillecode-access').first()
        kit_advanced = Kit.objects.filter(slug='braillecode-advanced').first()
        skill_01 = Skill.objects.filter(code='EF01CO01').first()
        skill_04 = Skill.objects.filter(code='EF01CO04').first()
        skill_05 = Skill.objects.filter(code='EF01CO05').first()

        activities = [
            {
                'slug': 'missao-rotina-secreta',
                'title': 'Missão: rotina secreta',
                'summary': 'A turma vira agente secreto: monta a rotina do dia, executa e desvenda o “bug” escondido na ordem.',
                'cover_art_label': '1→2→3',
                'accent_color': '#ffe18a',
                'duration_minutes': 25,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Reconhecer a rotina como algoritmo.\nOrdenar passos com clareza.\nPerceber que mudar a ordem muda o resultado.',
                'materials': 'Cartões com palavras e símbolos\nIdentificação tátil / Braille\nEspaço compartilhado na mesa ou no chão',
                'steps': 'Escolha uma rotina da turma (acordar, lanche, saída).\nDistribua cartões e leia cada passo em voz alta.\nOrganize e execute a sequência juntos como uma missão.\nTroque um cartão de propósito e descubram o “bug” da rotina.',
                'pedagogical_notes': 'Comece pelo concreto: o estudante já vive rotinas. Transforme em jogo de missão para engajar e incluir diferentes perfis sensoriais.',
                'accessibility_notes': 'Cartões táteis, descrição oral e símbolos ampliados. Duplas mistas na montagem.',
                'challenges': 'Cronometre a missão em equipe.\nCrie a “rotina sabotar” com um cartão fora do lugar.\nInventem a rotina da escola com novos cartões.',
                'assessment': 'Descreve a ordem com as próprias palavras\nSegue a sequência sem pular etapas\nExplica o que acontece quando a ordem muda',
                'video_script': 'Mostre três cartões, descreva cada etapa e demonstre a troca de ordem.',
                'kit': kit_start,
                'phase': phase_seq,
                'skills': [s for s in [skill_02] if s],
                'topic': 'Sequências',
                'stage_key': 'iniciais',
            },
            {
                'slug': 'robo-perdido-no-tabuleiro',
                'title': 'Robô perdido no tabuleiro',
                'summary': 'Salve o robô! Programe o caminho com comandos, chegue ao tesouro e corrija os erros no meio da aventura.',
                'cover_art_label': '↑→↓',
                'accent_color': '#b8ead6',
                'duration_minutes': 30,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Criar um algoritmo para alcançar um objetivo.\nTestar e corrigir instruções (depuração).\nComparar soluções diferentes para o mesmo problema.',
                'materials': 'Tabuleiro tátil ou grade\nFichas de direção\nMarcador / peão',
                'steps': 'Defina a “base” e o “tesouro” no tabuleiro.\nCombine o significado de cada comando com a turma.\nMonte a sequência e mova o robô passo a passo.\nCompare rotas e corrija os erros encontrados.',
                'pedagogical_notes': 'O algoritmo vira jogo de resgate. Errar o caminho é o momento da depuração — celebre a correção em voz alta.',
                'accessibility_notes': 'Limites táteis, instruções faladas e peças distinguíveis por forma.',
                'challenges': 'Chegue com o menor número de comandos.\nBloqueie uma casa e peça um desvio.\nUm estudante dita; outro executa sem ver o tabuleiro.',
                'assessment': 'A sequência alcança o objetivo\nO estudante revisa e corrige passos\nExplica por que uma solução funciona',
                'video_script': 'Apresente o tabuleiro, monte três comandos e corrija um erro.',
                'kit': kit_logic,
                'phase': phase_seq,
                'skills': [s for s in [skill_03] if s],
                'topic': 'Algoritmos',
                'stage_key': 'iniciais',
            },
            {
                'slug': 'detetive-de-padroes',
                'title': 'Detetive de padrões',
                'summary': 'Lupa na mão: complete a sequência, descubra a regra secreta e desafie a turma com um padrão novo.',
                'cover_art_label': '●■●■',
                'accent_color': '#ffd6e3',
                'duration_minutes': 20,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Identificar regularidades em sequências.\nExplicar a regra do padrão.\nCriar um padrão original para o grupo decifrar.',
                'materials': 'Peças com formas e texturas diferentes\nEspaço linear para a sequência',
                'steps': 'Apresente uma sequência alternada incompleta.\nExplore as peças com as mãos e os olhos.\nComplete a sequência e justifique a escolha.\nCrie um padrão próprio e desafie a turma.',
                'pedagogical_notes': 'Padrões abrem a porta da generalização. Peça que verbalizem a regra — isso prepara a abstração.',
                'accessibility_notes': 'Diferencie peças por forma e textura, não só por cor.',
                'challenges': 'Padrão de 3 elementos.\nPadrão “com erro” para a turma encontrar.\nPadrão sonoro (palma/toque) espelhando as peças.',
                'assessment': 'Identifica a regra de repetição\nExplica a escolha da próxima peça\nCria um padrão compreensível para os colegas',
                'video_script': 'Mostre um padrão alternado e peça a próxima peça.',
                'kit': kit_start,
                'phase': phase_disc,
                'skills': [s for s in [skill_01] if s],
                'topic': 'Padrões',
                'stage_key': 'iniciais',
            },
            {
                'slug': 'caca-ao-bug',
                'title': 'Caça ao bug',
                'summary': 'Tem um erro escondido na sequência! A turma vira equipe de depuradores e salva a missão.',
                'cover_art_label': '🐛→✓',
                'accent_color': '#ffd0bc',
                'duration_minutes': 25,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Identificar erros em um algoritmo.\nPropor correções com justificativa.\nTrabalhar colaboração na depuração.',
                'materials': 'Sequência montada com um erro proposital\nPeças BrailleCode\nCartões “bug encontrado”',
                'steps': 'Mostre uma sequência que “não funciona”.\nA turma narra o que deveria acontecer.\nLocalizem o bug e proponham a correção.\nTestem de novo e celebrem a versão final.',
                'pedagogical_notes': 'Depuração é habilidade central. Transforme o erro em mistério lúdico, nunca em falha do estudante.',
                'accessibility_notes': 'Narração oral completa da sequência e peças táteis para reordenar.',
                'challenges': 'Dois bugs na mesma missão.\nTempo limitado para a caçada.\nCada dupla esconde um bug para a outra.',
                'assessment': 'Localiza o erro\nExplica por que a sequência falhava\nAplica a correção com sucesso',
                'video_script': 'Mostre uma sequência quebrada e a correção em três passos.',
                'kit': kit_logic or kit_start,
                'phase': phase_seq,
                'skills': [s for s in [skill_03] if s],
                'topic': 'Depuração',
                'stage_key': 'iniciais',
            },
            {
                'slug': 'tesouro-das-variaveis',
                'title': 'Tesouro das variáveis',
                'summary': 'Caixas A e B guardam o tesouro: atribua valores, troque pistas e descubra o que cada variável esconde.',
                'cover_art_label': 'A←B',
                'accent_color': '#c5d8ff',
                'duration_minutes': 35,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'objectives': 'Representar variáveis com peças concretas.\nDistinguir atribuição de comparação.\nObservar o que acontece quando um valor muda.',
                'materials': 'Peças de atribuição\nCartões de valores\nEspaço para “baús” A e B',
                'steps': 'Defina B = 5 com a peça correspondente.\nMonte A ← B e narre a transferência do tesouro.\nMostre o valor atual de A.\nAltere B e discuta se A muda — e quando.',
                'pedagogical_notes': 'Variável vira baú que guarda valor. Use analogias do cotidiano e peça narrar cada operação.',
                'accessibility_notes': 'Leia comandos em linguagem natural e use identificação tátil.',
                'challenges': 'Cadeia A ← B ← C.\nDois valores iguais com significados diferentes.\n“Bug”: atribuir na ordem errada e corrigir.',
                'assessment': 'Diferencia atribuição de igualdade\nExplica o valor de A após A ← B\nPrevê o efeito de mudar B',
                'video_script': 'Demonstre B = 5 e A ← B, narrando a transferência.',
                'kit': kit_logic,
                'phase': phase_res,
                'skills': [],
                'topic': 'Atribuição',
                'stage_key': 'finais',
            },
            {
                'slug': 'encruzilhada-se-senao',
                'title': 'Encruzilhada SE / SENÃO',
                'summary': 'A turma chega a uma encruzilhada: escolha o caminho verdadeiro ou falso e veja a lógica em movimento.',
                'cover_art_label': 'SE/SENÃO',
                'accent_color': '#ddd0ff',
                'duration_minutes': 40,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'objectives': 'Compreender condições verdadeiras e falsas.\nSeguir caminhos alternativos.\nJustificar qual ramo é executado.',
                'materials': 'Peças condicionais\nCartões de valores\nMarcadores de caminho SE e SENÃO',
                'steps': 'Defina A = 4 e B = 2.\nMonte a condição A > B.\nEscolha uma saída para cada caso — a turma pode “caminhar” pelos ramos.\nAltere os valores e percorra de novo.',
                'pedagogical_notes': 'Trate SE/SENÃO como aventura de encruzilhada: o corpo da turma reforça a decisão.',
                'accessibility_notes': 'Identifique caminhos por posição/textura e verbalize a condição.',
                'challenges': 'Condição A = B.\nDuas condições em sequência.\nRegra da vida real (se chove… senão…).',
                'assessment': 'Explica qual caminho é executado e por quê\nTesta a condição com novos valores\nPropõe uma condição do cotidiano',
                'video_script': 'Apresente condição verdadeira e depois o senão.',
                'kit': kit_logic,
                'phase': phase_dec,
                'skills': [],
                'topic': 'Condições',
                'stage_key': 'finais',
            },
            {
                'slug': 'orquestra-de-comandos',
                'title': 'Orquestra de comandos',
                'summary': 'Cada estudante é um instrumento: a turma executa a sequência em coro, no tempo certo.',
                'cover_art_label': '♪→♪',
                'accent_color': '#c9f0df',
                'duration_minutes': 30,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Executar uma sequência colaborativa.\nRespeitar ordem e sincronia.\nRefletir sobre papéis em um algoritmo.',
                'materials': 'Cartões de comando\nSinais sonoros ou táteis de início/fim\nEspaço para a “orquestra” em círculo',
                'steps': 'Distribua um comando por estudante.\nEnsaiem a ordem completa em voz alta.\nExecute a “música” da sequência.\nTroquem papéis e comparem o resultado.',
                'pedagogical_notes': 'Colaboração vira metáfora de programa: cada peça importa e a ordem importa mais ainda.',
                'accessibility_notes': 'Sinais sonoros, toques guias e descrição oral de cada papel.',
                'challenges': 'Acelerar o ritmo sem perder a ordem.\nIncluir um comando “silêncio”.\nUm maestro dita; a orquestra executa.',
                'assessment': 'Mantém a ordem dos comandos\nExplica o próprio papel na sequência\nColabora na correção coletiva',
                'video_script': 'Mostre a orquestra executando três comandos em sincronia.',
                'kit': kit_access or kit_start,
                'phase': phase_seq,
                'skills': [s for s in [skill_02] if s],
                'topic': 'Colaboração',
                'stage_key': 'iniciais',
            },
            {
                'slug': 'loop-da-danca',
                'title': 'Loop da dança',
                'summary': 'Repita o passo, acelere e pare: a turma sente o que é um laço de repetição com o corpo.',
                'cover_art_label': '↻×3',
                'accent_color': '#ffe9a0',
                'duration_minutes': 30,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'objectives': 'Compreender repetição como bloco de um algoritmo.\nContar ciclos com clareza.\nAdaptar um loop a um novo objetivo.',
                'materials': 'Cartões de ação e de repetição\nMarcador de contagem\nEspaço livre para movimento',
                'steps': 'Crie uma dança curta de 2 ou 3 passos.\nDefina quantas vezes o loop se repete.\nExecute e conte os ciclos em voz alta.\nMude o número de repetições e compare o efeito.',
                'pedagogical_notes': 'Repetição deixa de ser abstrata quando o corpo conta os ciclos. Conecte depois às peças de automatizar.',
                'accessibility_notes': 'Contagem oral e tátil; movimentos adaptáveis sentados ou em pé.',
                'challenges': 'Loop dentro de outro desafio (chegar a um ponto).\n“Pare quando…” com condição simples.\nInventar uma dança nova com o mesmo loop.',
                'assessment': 'Explica o que se repete\nConta os ciclos corretamente\nAjusta o número de repetições com intenção',
                'video_script': 'Mostre três ciclos de uma dança simples com contagem.',
                'kit': kit_logic,
                'phase': phase_auto,
                'skills': [],
                'topic': 'Repetições',
                'stage_key': 'finais',
            },
            {
                'slug': 'ponte-do-toque-ao-codigo',
                'title': 'Ponte do toque ao código',
                'summary': 'Do bloco ao digital: monte a lógica com as mãos e compare com a representação no ecossistema BrailleCode.',
                'cover_art_label': '⠿→code',
                'accent_color': '#ffd0ab',
                'duration_minutes': 50,
                'modality': Activity.Modality.HYBRID,
                'level': Activity.Level.ADVANCED,
                'objectives': 'Traduzir um algoritmo físico em representação digital.\nComparar intenção e resultado.\nRefletir sobre erros de interpretação.',
                'materials': 'Peças lógicas BrailleCode\nDispositivo com o ecossistema digital\nRoteiro da operação simples',
                'steps': 'Proponha uma operação simples em grupo.\nMonte atribuições e saída com as peças.\nCapture a montagem no ecossistema digital.\nCompare a representação com a lógica esperada.',
                'pedagogical_notes': 'Feche o ciclo concreto → simbólico. O kit permanece no centro; o digital confirma a leitura.',
                'accessibility_notes': 'Use a narração do aplicativo e a revisão oral da montagem.',
                'challenges': 'Operação com duas variáveis.\nEncontrar e explicar um “bug” de leitura.\nRecontar o algoritmo só com palavras.',
                'assessment': 'Explica a relação entre comando físico e representação digital\nIdentifica divergências e corrige\nNarra o algoritmo completo ao final',
                'video_script': 'Mostre montagem, captura e interpretação.',
                'kit': kit_advanced or kit_logic,
                'phase': phase_prog,
                'skills': [s for s in [skill_05] if s],
                'topic': 'Programação',
                'stage_key': 'medio',
            },
            {
                'slug': 'mensagem-codificada',
                'title': 'Mensagem codificada',
                'summary': 'Crie e decifre um código secreto: a informação muda de forma, mas a mensagem continua a mesma.',
                'cover_art_label': 'Aa↔⠿',
                'accent_color': '#e8d9ff',
                'duration_minutes': 35,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Reconhecer que a informação pode ser representada de vários jeitos.\nCodificar e decodificar uma mensagem simples.\nRelacionar símbolos, Braille e linguagem oral.',
                'materials': 'Cartões com letras, símbolos e Braille\nTabela-guia acessível\nEspaço para troca de mensagens entre duplas',
                'steps': 'Combine um código simples com a turma.\nCada dupla cria uma mensagem curta.\nTroquem e decodifiquem em voz alta.\nDiscutam o que permaneceu igual na mensagem.',
                'pedagogical_notes': 'Introdução lúdica a codificação e mundo digital — sem tela, com forte apelo inclusivo.',
                'accessibility_notes': 'Tabela tátil, leitura oral e tempo generoso para decodificar.',
                'challenges': 'Mensagem com um erro proposital.\nCódigo criado pela própria turma.\nVersão sonora da mesma mensagem.',
                'assessment': 'Codifica com a regra combinada\nDecodifica corretamente\nExplica que a informação pode mudar de forma',
                'video_script': 'Mostre uma mensagem em símbolos e a versão decodificada.',
                'kit': kit_access or kit_start,
                'phase': phase_disc,
                'skills': [s for s in [skill_04, skill_05] if s],
                'topic': 'Codificação',
                'stage_key': 'iniciais',
            },
        ]

        stage_af = SchoolStage.objects.filter(name__icontains='Anos finais').first()
        stage_em = SchoolStage.objects.filter(name__icontains='Ensino Médio').first()

        for i, data in enumerate(activities, start=1):
            st = stage
            if data.get('stage_key') == 'finais':
                st = stage_af or stage
            elif data.get('stage_key') == 'medio':
                st = stage_em or stage
            activity, _ = self._upsert(
                Activity,
                {'slug': data['slug']},
                {
                    'title': data['title'],
                    'summary': data['summary'],
                    'objectives': data.get('objectives') or data['summary'],
                    'cover_art_label': data['cover_art_label'],
                    'accent_color': data['accent_color'],
                    'duration_minutes': data['duration_minutes'],
                    'modality': data['modality'],
                    'level': data['level'],
                    'materials': data['materials'],
                    'steps': data['steps'],
                    'pedagogical_notes': data.get('pedagogical_notes', ''),
                    'challenges': data.get('challenges', ''),
                    'accessibility_notes': data['accessibility_notes'],
                    'assessment': data['assessment'],
                    'video_script': data['video_script'],
                    'accessibility_tags': 'tátil, visual, sonora, colaboração',
                    'school_stage': st,
                    'school_year': year if st == stage else None,
                    'kit': data['kit'],
                    'learning_phase': data['phase'],
                    'topic': data['topic'],
                    'sort_order': i,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            if axis_pc:
                activity.curriculum_axes.set([axis_pc])
            skills = [s for s in (data.get('skills') or []) if s]
            if skills:
                activity.skills.set(skills)
                for skill in skills:
                    PedagogicalLink.objects.update_or_create(
                        activity=activity,
                        skill=skill,
                        defaults={
                            'kit': data['kit'],
                            'learning_phase': data['phase'],
                            'is_proposed_association': True,
                            'assessment_note': data['assessment'],
                        },
                    )

        # Atividades antigas do seed anterior saem do ar público.
        legacy_slugs = {
            'organize-a-rotina',
            'o-caminho-correto',
            'descubra-o-padrao',
            'variaveis-sem-misterio',
            'a-maquina-de-decisoes',
            'do-problema-ao-python',
        }
        Activity.objects.filter(slug__in=legacy_slugs).update(status='archived')

    def _institutional(self):
        from datetime import date

        self._upsert(
            Award,
            {'title': '1º lugar — Ideathon da UPE'},
            {
                'year': 2025,
                'description': 'Primeiro lugar no Ideathon da Universidade de Pernambuco, em 15 de dezembro de 2025.',
                'verification_note': '',
                'is_verified': True,
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )
        self._upsert(
            Award,
            {'title': 'Ciência Jovem 2026'},
            {
                'year': 2026,
                'description': 'Reconhecimento nacional da trajetória da BrailleCode, com apresentação institucional em Brasília.',
                'verification_note': '',
                'is_verified': True,
                'status': PUBLISHED,
                'sort_order': 2,
                'published_at': timezone.now(),
            },
        )
        self._upsert(
            Event,
            {'title': 'Ideathon da UPE'},
            {
                'event_date': date(2025, 12, 15),
                'location': 'Universidade de Pernambuco',
                'description': '1º lugar no Ideathon da UPE — marco da trajetória da BrailleCode.',
                'is_planned': False,
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )
        self._upsert(
            Event,
            {'title': 'Apresentação institucional em Brasília'},
            {
                'location': 'Brasília',
                'description': 'Apresentação da BrailleCode a gestores e instituições de educação.',
                'is_planned': True,
                'status': PUBLISHED,
                'sort_order': 2,
                'published_at': timezone.now(),
            },
        )
        for kind, title, body in [
            ('origin', 'Origem', 'O projeto começou em 2023 no Laboratório Espaço Cria e Clube de Robótica Suassuna, na ETE Ariano Vilar Suassuna, em Garanhuns, Pernambuco.'),
            ('mission', 'Missão', 'Tornar o ensino de computação acessível, concreto e compartilhado para todos os estudantes.'),
            ('vision', 'Visão', 'Ser referência brasileira em tecnologia educacional inclusiva para redes de ensino.'),
        ]:
            self._upsert(
                MissionVision,
                {'kind': kind},
                {'title': title, 'body': body, 'status': PUBLISHED, 'published_at': timezone.now()},
            )
        for i, (title, desc) in enumerate([
            ('Inclusão', 'Acessibilidade como parte da arquitetura pedagógica, não como complemento.'),
            ('Investigação', 'Evolução baseada em evidências, escola e pesquisa.'),
            ('Responsabilidade', 'Proteção da propriedade intelectual e dos dados institucionais.'),
        ], start=1):
            self._upsert(
                InstitutionalValue,
                {'title': title},
                {'description': desc, 'sort_order': i, 'status': PUBLISHED, 'published_at': timezone.now()},
            )

    def _faqs_ctas(self):
        faqs = [
            (
                'O que o aplicativo BrailleCode faz?',
                'Orienta o enquadramento por áudio, lê os blocos físicos na foto, narra a lógica '
                'em português e gera o código Python correspondente — do toque ao código na mesma aula.',
            ),
            (
                'O aplicativo está disponível para download?',
                'O acesso é institucional. Agende uma demonstração para ver câmera guiada, '
                'narração e geração de Python ao vivo.',
            ),
            ('Há preços publicados no site?', 'Não. Valores comerciais são tratados em conversa institucional.'),
            ('Funciona sem computador?', 'Sim. Há percurso desplugado com materiais manipuláveis; o app entra no modo híbrido.'),
            ('A BrailleCode é homologada pelo MEC?', 'O alinhamento à BNCC Computação é pedagógico e rastreável. Não afirmamos homologação sem documentação comprobatória.'),
        ]
        for i, (q, a) in enumerate(faqs, start=1):
            self._upsert(
                FAQ,
                {'question': q},
                {'answer': a, 'sort_order': i, 'status': PUBLISHED, 'published_at': timezone.now()},
            )

        self._upsert(
            CTABlock,
            {'title': 'Solicite uma demonstração institucional'},
            {
                'body': 'Veja kits, o aplicativo lendo os blocos e a geração de Python com a equipe.',
                'button_label': 'Fale com nossa equipe',
                'button_url': '/contato/?objective=demo',
                'page_slug': 'home',
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )
