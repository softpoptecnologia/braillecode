"""Popula conteúdos demonstrativos institucionais (idempotente)."""

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.academy.models import Activity, MiniVideo, VideoCategory
from apps.catalog.models import Kit, LearningPhase, ProductLine
from apps.cms.models import (
    Banner,
    CTABlock,
    FAQ,
    HomeSection,
    PageContent,
    SiteSettings,
)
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
        self._catalog()
        self._curriculum()
        self._academy()
        self._institutional()
        self._faqs_ctas()
        self.stdout.write(self.style.SUCCESS('seed_demo concluído com sucesso.'))

    def _upsert(self, model, lookup, defaults):
        obj, created = model.objects.update_or_create(defaults=defaults, **lookup)
        return obj, created

    def _pages(self):
        pages = [
            ('nossos-kits', 'Nossos kits', 'Catálogo', 'Família de kits físicos para computação inclusiva.'),
            ('como-funciona', 'Como funciona', 'Metodologia', 'Do toque à interpretação da lógica.'),
            ('jornada-de-aprendizagem', 'Jornada de aprendizagem', 'Progressão', 'Do descobrir ao criar.'),
            ('academy', 'BrailleCode Academy', 'Biblioteca', 'Atividades demonstrativas e mini vídeos.'),
            ('bncc-computacao', 'BNCC Computação', 'Currículo', 'Eixos e habilidades oficiais rastreáveis.'),
            ('computacao-desplugada', 'Computação desplugada', 'Infraestrutura', 'Comece sem laboratório.'),
            ('educacao-inclusiva', 'Educação inclusiva', 'Acessibilidade', 'Experiências compartilhadas.'),
            ('para-educadores', 'Para educadores', 'Docência', 'Planos, metodologias e orientações.'),
            ('para-escolas-e-governos', 'Para escolas e governos', 'Institucional', 'Soluções para gestores e redes.'),
            ('ciencia-e-inovacao', 'Ciência e inovação', 'Pesquisa', 'Origem escolar e reconhecimento científico.'),
            ('quem-somos', 'Quem somos', 'Institucional', 'Missão, visão e valores da BrailleCode.'),
            ('contato', 'Contato', 'Comercial', 'Central de manifestação de interesse.'),
            ('privacidade', 'Privacidade', 'Proteção de dados', 'Aviso sobre dados institucionais coletados.'),
            ('demonstracoes', 'Demonstrações', 'Tecnologia', 'Experiências educativas sem download do app.'),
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

    def _home(self):
        sections = [
            ('hero', 'Todo estudante pode aprender computação.', 'Transformamos o ensino de computação em experiências físicas, digitais e sensoriais.', 'Inovação educacional brasileira', 'Conheça nossos kits', '/kits/', 'Explore as atividades', '/academy/', 1),
            ('problem', 'Computação ainda chega de forma desigual.', 'Escolas enfrentam barreiras de infraestrutura e acessibilidade.', 'O desafio', '', '', '', '', 2),
            ('solution', 'Kits físicos. Lógica sensível. Tecnologia sob controle.', 'Produto físico no centro, ecossistema digital proprietário em demonstrações controladas.', 'A solução', 'Veja como funciona', '/como-funciona/', '', '', 3),
            ('kits', 'Uma jornada. Infinitas descobertas.', 'Linhas futuras aparecem como pesquisa — nunca como disponibilidade comercial inventada.', 'Nossos kits', '', '', '', '', 4),
            ('learning', 'A lógica começa nas mãos.', 'Da exploração física à programação digital.', 'Jornada', '', '', '', '', 5),
            ('inclusion', 'O mesmo desafio. Diferentes formas de interagir.', 'Toque, visão, áudio e colaboração em experiências compartilhadas.', 'Inclusão', '', '', '', '', 6),
            ('bncc', 'Alinhamento curricular rastreável.', 'Referência ao complemento de Computação à BNCC, sem alegar homologação MEC.', 'BNCC', '', '', '', '', 7),
            ('science', 'Inovação que nasce na escola pública.', 'De Garanhuns/PE para o Brasil.', 'Ciência', '', '', '', '', 8),
            ('activities', 'Atividades para experimentar e compartilhar.', 'Biblioteca pública demonstrativa.', 'Academy', '', '', '', '', 9),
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
                'subtitle': 'Projeto com reconhecimento na Ciência Jovem 2026 · apresentação ao MEC prevista em Brasília.',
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
            (5, 'Automatizar', 'Repetições', False, 'Depende de desenvolvimento futuro'),
            (6, 'Programar', 'Código digital', True, ''),
            (7, 'Criar', 'Projetos autorais', False, 'Consolidação progressiva'),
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

        lines = [
            ('BrailleCode Start', 'braillecode-start', '#ffe18a', '●,■', False, 1,
             'Padrões, classificação e primeiras sequências.', Kit.CommercialStatus.DEVELOPMENT, False),
            ('BrailleCode Logic', 'braillecode-logic', '#c5d8ff', 'SE,→', False, 2,
             'Algoritmos físicos, atribuições, comparações e decisões.', Kit.CommercialStatus.PROTOTYPE, True),
            ('BrailleCode Access', 'braillecode-access', '#b8ead6', '⠃,Aa', False, 3,
             'Ampliação de recursos táteis, visuais e sonoros.', Kit.CommercialStatus.DEVELOPMENT, False),
            ('BrailleCode Advanced', 'braillecode-advanced', '#ffd0ab', '{},Py', False, 4,
             'Ponte entre montagem física e código digital.', Kit.CommercialStatus.DEVELOPMENT, False),
            ('BrailleCode Neuro', 'braillecode-neuro', '#ddd0ff', '1,2', True, 5,
             'Linha futura de pesquisa — sem alegações terapêuticas.', Kit.CommercialStatus.RESEARCH, False),
        ]
        for name, slug, color, icons, research, order, summary, cstatus, highlight in lines:
            line, _ = self._upsert(
                ProductLine,
                {'slug': slug},
                {
                    'name': name,
                    'short_description': summary,
                    'description': summary,
                    'accent_color': color,
                    'icon_labels': icons,
                    'is_research_line': research,
                    'sort_order': order,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            notes = {
                'braillecode-logic': (
                    'Base no protótipo existente. Reconhecimento de blocos e geração de representação '
                    'em Python no ecossistema proprietário. Configuração comercial em definição.'
                ),
                'braillecode-neuro': (
                    'Linha futura para investigar necessidades educacionais de estudantes autistas, '
                    'com participação de especialistas. Sem eficácia alegada e sem disponibilidade comercial.'
                ),
            }
            kit, _ = self._upsert(
                Kit,
                {'slug': slug},
                {
                    'product_line': line,
                    'name': name,
                    'summary': summary,
                    'description': notes.get(slug, summary + ' Conteúdos e composição sob gestão do CMS.'),
                    'audience': 'Estudantes cegos, com baixa visão e não cegos; educadores; AEE',
                    'education_stage': 'Anos iniciais ao Ensino Médio (conforme linha)',
                    'objectives': 'Desenvolver pensamento computacional por experiências concretas e acessíveis.',
                    'accessibility_features': 'Braille, contraste, símbolos, colaboração e apoio sonoro no ecossistema.',
                    'usage_modality': 'Desplugada / Híbrida',
                    'commercial_status': cstatus,
                    'highlight_existing': highlight,
                    'accent_color': color,
                    'sort_order': order,
                    'status': PUBLISHED,
                    'published_at': timezone.now(),
                },
            )
            kit.learning_phases.set(phases[:4] if not research else phases[:2])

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
            ('Mundo digital', 'Representação de informações e relação entre o físico e o digital.', 'Expansão curricular planejada', 2),
            ('Cultura digital', 'Colaboração, participação e uso responsável da tecnologia.', 'Expansão curricular planejada', 3),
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
            self._upsert(
                MiniVideo,
                {'slug': f'roteiro-{cat.slug}'},
                {
                    'category': cat,
                    'title': f'Roteiro — {name}',
                    'summary': 'Mini vídeo educacional em preparação.',
                    'is_media_ready': False,
                    'script_notes': f'Roteiro proposto para a categoria {name}. Gravação, legendas e transcrição pendentes.',
                    'status': PUBLISHED,
                    'sort_order': i,
                    'published_at': timezone.now(),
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

        activities = [
            {
                'slug': 'organize-a-rotina',
                'title': 'Organize a rotina',
                'summary': 'Identifique e siga instruções para uma tarefa cotidiana.',
                'cover_art_label': '1→2→3',
                'accent_color': '#ffe18a',
                'duration_minutes': 20,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'materials': 'Cartões com palavras, símbolos e identificação tátil.',
                'steps': 'Escolha uma rotina conhecida pela turma.\nDistribua cartões acessíveis.\nOrganize e execute a sequência.\nTroque a ordem e discuta o resultado.',
                'accessibility_notes': 'Cartões táteis, descrição oral e símbolos ampliados.',
                'assessment': 'O estudante descreve e segue a ordem das instruções?',
                'video_script': 'Mostre três cartões, descreva cada etapa e demonstre a troca de ordem.',
                'kit': kit_start,
                'phase': phase_seq,
                'skills': [skill_02] if skill_02 else [],
                'topic': 'Sequências',
            },
            {
                'slug': 'o-caminho-correto',
                'title': 'O caminho correto',
                'summary': 'Crie e reorganize instruções para alcançar um objetivo.',
                'cover_art_label': '↑→↓',
                'accent_color': '#b8ead6',
                'duration_minutes': 30,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'materials': 'Tabuleiro tátil ou grade, fichas de direção e marcador.',
                'steps': 'Defina partida e chegada.\nCombine o significado das instruções.\nMonte a sequência e mova o marcador.\nCompare soluções e corrija os passos.',
                'accessibility_notes': 'Limites táteis, instruções faladas e peças distinguíveis por forma.',
                'assessment': 'A sequência alcança o objetivo? O estudante consegue revisá-la?',
                'video_script': 'Apresente o tabuleiro, monte três comandos e corrija um erro.',
                'kit': kit_logic,
                'phase': phase_seq,
                'skills': [skill_03] if skill_03 else [],
                'topic': 'Algoritmos',
            },
            {
                'slug': 'descubra-o-padrao',
                'title': 'Descubra o padrão',
                'summary': 'Complete e explique padrões usando peças.',
                'cover_art_label': '●■●■',
                'accent_color': '#ffd6e3',
                'duration_minutes': 20,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'materials': 'Peças com diferentes formas e texturas.',
                'steps': 'Crie uma sequência alternada.\nExplore as peças.\nComplete a sequência.\nCrie um padrão próprio.',
                'accessibility_notes': 'Diferencie peças por forma e textura, não só por cor.',
                'assessment': 'O estudante identifica e explica a regra de repetição?',
                'video_script': 'Mostre um padrão alternado e peça a próxima peça.',
                'kit': kit_start,
                'phase': LearningPhase.objects.filter(slug='descobrir').first(),
                'skills': [],
                'topic': 'Padrões',
            },
            {
                'slug': 'variaveis-sem-misterio',
                'title': 'Variáveis sem mistério',
                'summary': 'Represente valores e atribuições com peças físicas.',
                'cover_art_label': 'A=B',
                'accent_color': '#c5d8ff',
                'duration_minutes': 35,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'materials': 'Peças de atribuição e cartões de valores.',
                'steps': 'Defina B = 5.\nMonte A = B.\nRepresente o valor de A.\nAltere B e discuta quando A muda.',
                'accessibility_notes': 'Leia comandos em linguagem natural e use identificação tátil.',
                'assessment': 'O estudante diferencia atribuição de igualdade matemática?',
                'video_script': 'Demonstre B = 5 e A = B, narrando a transferência de valor.',
                'kit': kit_logic,
                'phase': phase_res,
                'skills': [],
                'topic': 'Atribuição',
            },
            {
                'slug': 'a-maquina-de-decisoes',
                'title': 'A máquina de decisões',
                'summary': 'Explore caminhos alternativos de um algoritmo.',
                'cover_art_label': 'SE/SENÃO',
                'accent_color': '#ddd0ff',
                'duration_minutes': 40,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'materials': 'Peças condicionais, cartões de valores e saída.',
                'steps': 'Defina A = 4 e B = 2.\nMonte a condição A > B.\nEscolha uma saída para cada caso.\nAltere os valores e percorra novamente.',
                'accessibility_notes': 'Identifique caminhos por posição/textura e verbalize a condição.',
                'assessment': 'O estudante explica qual caminho é executado e por quê?',
                'video_script': 'Apresente condição verdadeira e depois o senão.',
                'kit': kit_logic,
                'phase': phase_dec,
                'skills': [],
                'topic': 'Condições',
            },
            {
                'slug': 'do-problema-ao-python',
                'title': 'Do problema ao Python',
                'summary': 'Compare um algoritmo físico com sua representação digital.',
                'cover_art_label': 'print',
                'accent_color': '#ffd0ab',
                'duration_minutes': 50,
                'modality': Activity.Modality.HYBRID,
                'level': Activity.Level.ADVANCED,
                'materials': 'Peças lógicas e dispositivo compatível com o protótipo (demonstração controlada).',
                'steps': 'Proponha uma operação simples.\nMonte atribuições e saída.\nQuando disponível, capture a montagem no ecossistema digital.\nCompare a representação gerada com a lógica esperada.',
                'accessibility_notes': 'Use narração disponível no protótipo e revisão oral.',
                'assessment': 'O estudante explica a relação entre comando físico e representação digital?',
                'video_script': 'Mostre montagem, captura e interpretação — sem expor detalhes estratégicos.',
                'kit': kit_logic,
                'phase': LearningPhase.objects.filter(slug='programar').first(),
                'skills': [],
                'topic': 'Programação',
            },
        ]

        stage_af = SchoolStage.objects.filter(name__icontains='Anos finais').first()
        stage_em = SchoolStage.objects.filter(name__icontains='Ensino Médio').first()

        for i, data in enumerate(activities, start=1):
            st = stage
            if data['slug'] in {'variaveis-sem-misterio', 'a-maquina-de-decisoes'}:
                st = stage_af or stage
            if data['slug'] == 'do-problema-ao-python':
                st = stage_em or stage
            activity, _ = self._upsert(
                Activity,
                {'slug': data['slug']},
                {
                    'title': data['title'],
                    'summary': data['summary'],
                    'objectives': data['summary'],
                    'cover_art_label': data['cover_art_label'],
                    'accent_color': data['accent_color'],
                    'duration_minutes': data['duration_minutes'],
                    'modality': data['modality'],
                    'level': data['level'],
                    'materials': data['materials'],
                    'steps': data['steps'],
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
            if data['skills']:
                activity.skills.set(data['skills'])
                for skill in data['skills']:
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

    def _institutional(self):
        self._upsert(
            Award,
            {'title': 'Ciência Jovem 2026'},
            {
                'year': 2026,
                'description': 'Reconhecimento nacional informado pela equipe. Apresentação ao Ministério da Educação prevista em Brasília.',
                'verification_note': 'Categoria oficial e registros fotográficos a inserir após confirmação.',
                'is_verified': False,
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )
        self._upsert(
            Event,
            {'title': 'Apresentação prevista ao MEC'},
            {
                'location': 'Brasília',
                'description': 'Apresentação institucional prevista. Data oficial a confirmar.',
                'is_planned': True,
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )
        for kind, title, body in [
            ('origin', 'Origem', 'O projeto nasceu no Laboratório Espaço Cria e Clube de Robótica Suassuna, na ETE Ariano Vilar Suassuna, em Garanhuns, Pernambuco.'),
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
            ('O aplicativo está disponível para download?', 'Não nesta fase. O aplicativo aparece apenas em demonstrações controladas do ecossistema.'),
            ('Há preços publicados no site?', 'Não. Valores comerciais são tratados em conversa institucional.'),
            ('Funciona sem computador?', 'Sim. Há percurso desplugado com materiais manipuláveis.'),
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
                'body': 'Converse com nossa equipe sobre kits, formação e projetos-piloto.',
                'button_label': 'Fale com nossa equipe',
                'button_url': '/contato/?objective=demo',
                'page_slug': 'home',
                'status': PUBLISHED,
                'sort_order': 1,
                'published_at': timezone.now(),
            },
        )
