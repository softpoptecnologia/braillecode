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
            ('academy', 'BrailleCode Academy', 'Biblioteca', 'Atividades práticas e mini vídeos educacionais.'),
            ('bncc-computacao', 'BNCC Computação', 'Currículo', 'Alinhamento rastreável com kits físicos, Braille e exemplos concretos para redes de ensino.'),
            ('computacao-desplugada', 'Computação desplugada', 'Infraestrutura', 'Comece sem laboratório.'),
            ('educacao-inclusiva', 'Educação inclusiva', 'Acessibilidade', 'Experiências compartilhadas.'),
            ('para-educadores', 'Para educadores', 'Docência', 'Planos, metodologias e orientações.'),
            ('para-escolas-e-governos', 'Para escolas e governos', 'Institucional', 'Computação inclusiva com kits físicos, Braille e BNCC — para escolas, secretarias e programas de inclusão.'),
            ('ciencia-e-inovacao', 'Ciência e inovação', 'Pesquisa', 'Da concepção na escola pública à atuação em educação e educação assistiva.'),
            ('quem-somos', 'Quem somos', 'Institucional', 'Missão, visão e valores da BrailleCode.'),
            ('contato', 'Fale com a BrailleCode', 'Comercial', 'Converse agora pelo WhatsApp ou envie uma solicitação institucional.'),
            ('privacidade', 'Privacidade', 'Proteção de dados', 'Aviso sobre dados institucionais coletados.'),
            ('demonstracoes', 'Demonstrações', 'Tecnologia', 'Blocos físicos com Braille formando algoritmos em movimento.'),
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
            ('solution', 'Kits físicos. Lógica sensível. Tecnologia sob controle.', 'Produto físico no centro, com ecossistema digital para apoiar a leitura da lógica montada.', 'A solução', 'Veja como funciona', '/como-funciona/', '', '', 3),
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
                'summary': 'Linha de pesquisa educacional — sequências previsíveis, sem alegações terapêuticas.',
                'cstatus': Kit.CommercialStatus.RESEARCH,
                'highlight': False,
                'audience': 'Escolas e especialistas parceiros em pesquisa educacional',
                'education_stage': 'Pesquisa educacional participativa',
                'usage_modality': 'Desplugada (estudo controlado)',
                'description': (
                    'O BrailleCode Neuro é uma linha de pesquisa educacional para investigar '
                    'experiências previsíveis e graduais, com participação de especialistas. '
                    'Não há alegação terapêutica de eficácia nem comercialização como tratamento.\n\n'
                    'Governo e universidades podem conversar sobre projetos-piloto de pesquisa.'
                ),
                'objectives': (
                    'Investigar sequências estruturadas e graduais\n'
                    'Registrar evidências pedagógicas com ética\n'
                    'Envolver especialistas e escolas parceiras'
                ),
                'accessibility': (
                    'Sequências previsíveis\n'
                    'Personalização sensorial sob protocolo de pesquisa\n'
                    'Sem alegações terapêuticas'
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

        activities = [
            {
                'slug': 'organize-a-rotina',
                'title': 'Organize a rotina',
                'summary': 'Transforme o dia a dia em um algoritmo: monte, execute e desafie a ordem das instruções.',
                'cover_art_label': '1→2→3',
                'accent_color': '#ffe18a',
                'duration_minutes': 20,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Reconhecer que uma rotina é uma sequência de instruções.\nOrdenar passos com clareza e propósito.\nPerceber que mudar a ordem muda o resultado.',
                'materials': 'Cartões com palavras e símbolos\nIdentificação tátil / Braille\nEspaço compartilhado na mesa ou no chão',
                'steps': 'Escolha uma rotina conhecida pela turma (acordar, café, escola).\nDistribua cartões acessíveis e leia cada passo em voz alta.\nOrganize e execute a sequência juntos.\nTroque a ordem de propósito e discuta o que “quebra” na rotina.',
                'pedagogical_notes': 'Comece pelo concreto: o estudante já vive rotinas. A atividade traduz isso em pensamento computacional — sequência, ordem e depuração — sem exigir tela. Ideal para aquecer a turma e incluir diferentes perfis sensoriais no mesmo desafio.',
                'accessibility_notes': 'Cartões táteis, descrição oral e símbolos ampliados. Permita montagem colaborativa em duplas mistas.',
                'challenges': 'Cronometre a montagem correta em equipe.\nCrie uma “rotina sabotar”: um cartão fora do lugar para a turma depurar.\nInventem uma rotina da escola (entrada, lanche, saída) com novos cartões.',
                'assessment': 'Descreve a ordem das instruções com as próprias palavras\nSegue a sequência sem pular etapas\nExplica o que acontece quando a ordem muda',
                'video_script': 'Mostre três cartões, descreva cada etapa e demonstre a troca de ordem.',
                'kit': kit_start,
                'phase': phase_seq,
                'skills': [skill_02] if skill_02 else [],
                'topic': 'Sequências',
            },
            {
                'slug': 'o-caminho-correto',
                'title': 'O caminho correto',
                'summary': 'Programe um percurso: comandos, objetivo e correção de erros no tabuleiro.',
                'cover_art_label': '↑→↓',
                'accent_color': '#b8ead6',
                'duration_minutes': 30,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Criar um algoritmo para alcançar um objetivo.\nTestar e corrigir instruções (depuração).\nComparar soluções diferentes para o mesmo problema.',
                'materials': 'Tabuleiro tátil ou grade\nFichas de direção\nMarcador / peão',
                'steps': 'Defina partida e chegada no tabuleiro.\nCombine o significado de cada comando com a turma.\nMonte a sequência e mova o marcador passo a passo.\nCompare soluções e corrija os erros encontrados.',
                'pedagogical_notes': 'Aqui o algoritmo vira jogo de tabuleiro. Errar o caminho não é fracasso: é o momento pedagógico da depuração. Incentive narrar cada movimento em voz alta.',
                'accessibility_notes': 'Limites táteis, instruções faladas e peças distinguíveis por forma.',
                'challenges': 'Chegue ao objetivo com o menor número de comandos.\nBloqueie uma casa e peça um desvio.\nUm estudante dita; outro executa sem ver o tabuleiro.',
                'assessment': 'A sequência alcança o objetivo\nO estudante revisa e corrige passos\nExplica por que uma solução funciona',
                'video_script': 'Apresente o tabuleiro, monte três comandos e corrija um erro.',
                'kit': kit_logic,
                'phase': phase_seq,
                'skills': [skill_03] if skill_03 else [],
                'topic': 'Algoritmos',
            },
            {
                'slug': 'descubra-o-padrao',
                'title': 'Descubra o padrão',
                'summary': 'Vire detetive de padrões: complete, explique e invente novas regras com peças.',
                'cover_art_label': '●■●■',
                'accent_color': '#ffd6e3',
                'duration_minutes': 20,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTRO,
                'objectives': 'Identificar regularidades em sequências.\nExplicar a regra do padrão com linguagem própria.\nCriar um padrão original para o grupo decifrar.',
                'materials': 'Peças com formas e texturas diferentes\nEspaço linear para a sequência',
                'steps': 'Apresente uma sequência alternada incompleta.\nExplore as peças com as mãos e os olhos.\nComplete a sequência e justifique a escolha.\nCrie um padrão próprio e desafie a turma.',
                'pedagogical_notes': 'Padrões são a porta de entrada para generalização. Peça que verbalizem a regra (“sempre depois do círculo vem o quadrado”) — isso prepara abstração futura.',
                'accessibility_notes': 'Diferencie peças por forma e textura, não só por cor.',
                'challenges': 'Padrão de 3 elementos.\nPadrão “com erro” para a turma encontrar.\nPadrão sonoro (palma/toque) espelhando as peças.',
                'assessment': 'Identifica a regra de repetição\nExplica a escolha da próxima peça\nCria um padrão compreensível para os colegas',
                'video_script': 'Mostre um padrão alternado e peça a próxima peça.',
                'kit': kit_start,
                'phase': LearningPhase.objects.filter(slug='descobrir').first(),
                'skills': [],
                'topic': 'Padrões',
            },
            {
                'slug': 'variaveis-sem-misterio',
                'title': 'Variáveis sem mistério',
                'summary': 'Dê nome e valor às ideias: atribuição física para entender variáveis de verdade.',
                'cover_art_label': 'A=B',
                'accent_color': '#c5d8ff',
                'duration_minutes': 35,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'objectives': 'Representar variáveis com peças concretas.\nDistinguir atribuição de comparação.\nObservar o que acontece quando um valor muda.',
                'materials': 'Peças de atribuição\nCartões de valores\nEspaço para “caixas” A e B',
                'steps': 'Defina B = 5 com a peça correspondente.\nMonte A = B e narre a transferência.\nRepresente o valor atual de A.\nAltere B e discuta se A muda — e quando.',
                'pedagogical_notes': 'Variável deixa de ser símbolo abstrato e vira caixa que guarda valor. Use analogias do cotidiano (mochila, etiqueta) e sempre peça para narrar a operação.',
                'accessibility_notes': 'Leia comandos em linguagem natural e use identificação tátil.',
                'challenges': 'Cadeia A ← B ← C.\nDois valores iguais com significados diferentes.\n“Bug”: atribuir na ordem errada e corrigir.',
                'assessment': 'Diferencia atribuição de igualdade matemática\nExplica o valor de A após A ← B\nPrevê o efeito de mudar B',
                'video_script': 'Demonstre B = 5 e A = B, narrando a transferência de valor.',
                'kit': kit_logic,
                'phase': phase_res,
                'skills': [],
                'topic': 'Atribuição',
            },
            {
                'slug': 'a-maquina-de-decisoes',
                'title': 'A máquina de decisões',
                'summary': 'Ligue a máquina SE/SENÃO: escolha caminhos e veja a lógica em movimento.',
                'cover_art_label': 'SE/SENÃO',
                'accent_color': '#ddd0ff',
                'duration_minutes': 40,
                'modality': Activity.Modality.UNPLUGGED,
                'level': Activity.Level.INTERMEDIATE,
                'objectives': 'Compreender condições verdadeiras e falsas.\nSeguir caminhos alternativos de um algoritmo.\nJustificar qual ramo é executado.',
                'materials': 'Peças condicionais\nCartões de valores\nMarcadores de caminho SE e SENÃO',
                'steps': 'Defina A = 4 e B = 2.\nMonte a condição A > B.\nEscolha uma saída para cada caso.\nAltere os valores e percorra o algoritmo de novo.',
                'pedagogical_notes': 'Decisão é o coração da programação. Trate SE/SENÃO como encruzilhada física: o corpo da turma pode até “caminhar” pelos dois ramos.',
                'accessibility_notes': 'Identifique caminhos por posição/textura e verbalize a condição.',
                'challenges': 'Condição A = B.\nDuas condições em sequência.\nA turma cria uma regra da vida real (se chove… senão…).',
                'assessment': 'Explica qual caminho é executado e por quê\nTesta a condição com novos valores\nPropõe uma condição do cotidiano',
                'video_script': 'Apresente condição verdadeira e depois o senão.',
                'kit': kit_logic,
                'phase': phase_dec,
                'skills': [],
                'topic': 'Condições',
            },
            {
                'slug': 'do-problema-ao-python',
                'title': 'Do problema ao Python',
                'summary': 'Do toque ao código: compare a montagem física com a representação digital.',
                'cover_art_label': 'print',
                'accent_color': '#ffd0ab',
                'duration_minutes': 50,
                'modality': Activity.Modality.HYBRID,
                'level': Activity.Level.ADVANCED,
                'objectives': 'Traduzir um algoritmo físico em representação digital.\nComparar intenção e resultado.\nRefletir sobre erros de interpretação.',
                'materials': 'Peças lógicas BrailleCode\nDispositivo compatível com o ecossistema\nRoteiro da operação simples',
                'steps': 'Proponha uma operação simples em grupo.\nMonte atribuições e saída com as peças.\nCapture a montagem no ecossistema digital, quando disponível.\nCompare a representação gerada com a lógica esperada.',
                'pedagogical_notes': 'Feche o ciclo do concreto ao simbólico. O kit continua no centro; o digital só confirma a leitura. Celebre a conversa sobre diferenças entre o que montaram e o que apareceu.',
                'accessibility_notes': 'Use a narração do aplicativo e a revisão oral da montagem.',
                'challenges': 'Operação com duas variáveis.\nEncontrar e explicar um “bug” de leitura.\nRecontar o algoritmo só com palavras, sem olhar as peças.',
                'assessment': 'Explica a relação entre comando físico e representação digital\nIdentifica divergências e corrige\nNarra o algoritmo completo ao final',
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
            ('O aplicativo está disponível para download?', 'O acesso ao aplicativo é institucional. Agende uma demonstração com a equipe para conhecer o ecossistema completo.'),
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
