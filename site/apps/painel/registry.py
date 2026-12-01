"""Registro de modelos gerenciáveis no painel AdminLTE."""

from dataclasses import dataclass

from django.apps import apps as django_apps


@dataclass(frozen=True)
class PainelResource:
    app_label: str
    model_name: str
    group: str
    icon: str = 'fas fa-folder'
    list_fields: tuple = ()
    search_fields: tuple = ()
    exclude_fields: tuple = ('created_at', 'updated_at')
    allow_add: bool = True
    allow_delete: bool = True
    order_by: tuple = ('-id',)
    admin_link: bool = True
    # Explicação em português: o que é e onde aparece no site público
    site_help: str = ''
    site_urls: tuple = ()  # caminhos públicos de exemplo

    @property
    def key(self):
        return f'{self.app_label}.{self.model_name}'

    def get_model(self):
        return django_apps.get_model(self.app_label, self.model_name)

    def verbose_name(self):
        return self.get_model()._meta.verbose_name

    def verbose_name_plural(self):
        return self.get_model()._meta.verbose_name_plural


RESOURCES = [
    # CMS
    PainelResource(
        'cms', 'sitesettings', 'Site e conteúdo', 'fas fa-cog',
        list_fields=('site_name', 'contact_email', 'whatsapp_number'),
        search_fields=('site_name', 'contact_email'),
        allow_add=False,
        allow_delete=False,
        order_by=('pk',),
        site_help=(
            'Configuração geral do site (só existe um registro). Controla nome, slogan, '
            'texto de apoio, e-mail de contato, número do WhatsApp (botão flutuante), '
            'mensagem padrão do WhatsApp, resumo de privacidade, texto do rodapé e a '
            'barra de acessibilidade. Só itens com status adequado / campos preenchidos '
            'aparecem publicamente.'
        ),
        site_urls=('/', '/contato/', 'rodapé e botão WhatsApp em todas as páginas'),
    ),
    PainelResource(
        'cms', 'homesection', 'Site e conteúdo', 'fas fa-home',
        list_fields=('key', 'title', 'status', 'is_featured', 'sort_order'),
        search_fields=('title', 'subtitle', 'body'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Blocos da página inicial. O campo “chave da seção” define qual faixa: '
            'Abertura (hero), Problema, Solução, Kits, Jornada, Inclusão, BNCC, '
            'Desplugada, Ciência, Atividades, Chamada comercial etc. Título e '
            'subtítulo alimentam os textos de cada faixa. Precisa estar Publicado.'
        ),
        site_urls=('/',),
    ),
    PainelResource(
        'cms', 'banner', 'Site e conteúdo', 'fas fa-bullhorn',
        list_fields=('title', 'tone', 'status', 'sort_order'),
        search_fields=('title', 'subtitle'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Faixas de destaque (ex.: premiações) logo abaixo do hero na página inicial. '
            'Os 3 primeiros publicados, pela ordem, entram na home.'
        ),
        site_urls=('/',),
    ),
    PainelResource(
        'cms', 'ctablock', 'Site e conteúdo', 'fas fa-mouse-pointer',
        list_fields=('title', 'button_label', 'page_slug', 'status', 'sort_order'),
        search_fields=('title', 'button_label'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Chamadas comerciais (título + botão). Deixe o slug da página vazio ou “home” '
            'para a home; use “instituicoes” para escolas e governos. Só publicados aparecem.'
        ),
        site_urls=('/', '/para-escolas-e-governos/'),
    ),
    PainelResource(
        'cms', 'faq', 'Site e conteúdo', 'fas fa-question-circle',
        list_fields=('question', 'category', 'status', 'sort_order'),
        search_fields=('question', 'answer'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Perguntas frequentes. Aparecem na home (até 6) e na página Para educadores '
            '(até 8), quando publicadas.'
        ),
        site_urls=('/', '/para-educadores/'),
    ),
    PainelResource(
        'cms', 'mediaasset', 'Site e conteúdo', 'fas fa-photo-video',
        list_fields=('title', 'media_type', 'is_ready', 'status', 'slot_key'),
        search_fields=('title', 'slot_key'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Biblioteca de mídias. Para as 3 telas do aplicativo no site, use as chaves: '
            'app-home, app-capture e app-result. Envie a imagem, marque “conteúdo disponível” '
            'e status Publicado — o site troca a imagem padrão automaticamente. Se não houver '
            'arquivo no painel, vale a imagem padrão do site.'
        ),
        site_urls=('/', '/aplicativo/', '/como-funciona/', '/demonstracoes/'),
    ),
    PainelResource(
        'cms', 'pagecontent', 'Site e conteúdo', 'fas fa-file-alt',
        list_fields=('title', 'slug', 'status', 'sort_order'),
        search_fields=('title', 'slug', 'body'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Textos das páginas institucionais. O slug liga ao endereço público, por exemplo: '
            'como-funciona, aplicativo, jornada-de-aprendizagem, bncc-computacao, '
            'computacao-desplugada, educacao-inclusiva, para-educadores, '
            'para-escolas-e-governos, ciencia-e-inovacao, quem-somos, privacidade, '
            'demonstracoes. Só status Publicado aparece no site.'
        ),
        site_urls=(
            '/como-funciona/',
            '/aplicativo/',
            '/jornada-de-aprendizagem/',
            '/bncc-computacao/',
            '/quem-somos/',
            '/privacidade/',
        ),
    ),
    # Catálogo
    PainelResource(
        'catalog', 'productline', 'Catálogo', 'fas fa-tags',
        list_fields=('name', 'is_research_line', 'status', 'sort_order'),
        search_fields=('name', 'short_description'),
        order_by=('sort_order', 'name'),
        site_help=(
            'Famílias de produto (ex.: Logic, Start, Access). Cada kit pertence a uma linha. '
            'Linhas publicadas organizam o catálogo e o destaque visual dos kits.'
        ),
        site_urls=('/kits/', '/'),
    ),
    PainelResource(
        'catalog', 'learningphase', 'Catálogo', 'fas fa-route',
        list_fields=('name', 'focus', 'is_available_now', 'status', 'sort_order'),
        search_fields=('name', 'focus'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Fases da jornada pedagógica (Descobrir, Sequenciar, Resolver…). Aparecem na '
            'home (mapa/trilha), em Como funciona, na Jornada de aprendizagem e na página '
            'de cada kit (fases ligadas ao kit).'
        ),
        site_urls=('/', '/como-funciona/', '/jornada-de-aprendizagem/', '/kits/.../'),
    ),
    PainelResource(
        'catalog', 'kit', 'Catálogo', 'fas fa-cube',
        list_fields=('name', 'product_line', 'commercial_status', 'status', 'sort_order'),
        search_fields=('name', 'summary'),
        order_by=('sort_order', 'name'),
        site_help=(
            'Produtos físicos da BrailleCode. Kits publicados entram na home (até 6), na '
            'lista /kits/, na página de detalhe, em instituições e em chamadas comerciais. '
            '“Destaque” prioriza em Como funciona.'
        ),
        site_urls=('/', '/kits/', '/kits/<slug>/', '/para-escolas-e-governos/'),
    ),
    PainelResource(
        'catalog', 'kitimage', 'Catálogo', 'fas fa-images',
        list_fields=('title', 'kit', 'is_placeholder', 'status'),
        search_fields=('title',),
        order_by=('sort_order', 'id'),
        site_help=(
            'Imagens da galeria de cada kit. Aparecem na página de detalhe do kit quando '
            'publicadas e vinculadas ao kit correto.'
        ),
        site_urls=('/kits/<slug>/',),
    ),
    # Academy
    PainelResource(
        'academy', 'videocategory', 'Atividades e vídeos', 'fas fa-folder-open',
        list_fields=('name', 'status', 'sort_order'),
        search_fields=('name',),
        order_by=('sort_order', 'name'),
        site_help='Categorias para organizar os mini-vídeos da área educacional.',
        site_urls=('/academy/',),
    ),
    PainelResource(
        'academy', 'minivideo', 'Atividades e vídeos', 'fas fa-video',
        list_fields=('title', 'category', 'is_media_ready', 'status', 'sort_order'),
        search_fields=('title',),
        order_by=('sort_order', 'id'),
        site_help=(
            'Vídeos curtos demonstrativos. Aparecem na área educacional quando publicados '
            'e com mídia pronta para reprodução.'
        ),
        site_urls=('/academy/',),
    ),
    PainelResource(
        'academy', 'learningtrail', 'Atividades e vídeos', 'fas fa-map',
        list_fields=('title', 'level', 'status', 'sort_order'),
        search_fields=('title',),
        order_by=('sort_order', 'id'),
        site_help=(
            'Trilhas de aprendizagem que agrupam atividades por nível. Usadas na área '
            'educacional para filtrar e organizar o percurso do educador.'
        ),
        site_urls=('/academy/',),
    ),
    PainelResource(
        'academy', 'activity', 'Atividades e vídeos', 'fas fa-tasks',
        list_fields=('title', 'modality', 'level', 'duration_minutes', 'kit', 'status'),
        search_fields=('title', 'summary'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Atividades / planos de aula. Publicadas entram na home (até 6), na área '
            'educacional, na página da atividade, em desplugada (se modalidade desplugada), '
            'para educadores e no detalhe do kit associado.'
        ),
        site_urls=(
            '/',
            '/academy/',
            '/academy/<slug>/',
            '/computacao-desplugada/',
            '/para-educadores/',
        ),
    ),
    # Currículo
    PainelResource(
        'curriculum', 'schoolstage', 'Currículo BNCC', 'fas fa-school',
        list_fields=('name', 'code', 'status', 'sort_order'),
        search_fields=('name', 'code'),
        order_by=('sort_order', 'id'),
        site_help=(
            'Etapas escolares (ex.: Anos iniciais). Usadas para classificar atividades e '
            'habilidades na Academy e no alinhamento curricular.'
        ),
        site_urls=('/academy/', '/bncc-computacao/'),
    ),
    PainelResource(
        'curriculum', 'schoolyear', 'Currículo BNCC', 'fas fa-calendar',
        list_fields=('name', 'stage', 'code', 'status', 'sort_order'),
        search_fields=('name', 'code'),
        order_by=('sort_order', 'id'),
        site_help='Anos/séries dentro de cada etapa escolar. Ligam habilidades e filtros pedagoógicos.',
        site_urls=('/academy/', '/bncc-computacao/'),
    ),
    PainelResource(
        'curriculum', 'curriculumaxis', 'Currículo BNCC', 'fas fa-project-diagram',
        list_fields=('name', 'status', 'sort_order'),
        search_fields=('name',),
        order_by=('sort_order', 'id'),
        site_help=(
            'Eixos da BNCC Computação (Pensamento computacional, Mundo digital, Cultura digital). '
            'Aparecem na home e na página BNCC.'
        ),
        site_urls=('/', '/bncc-computacao/'),
    ),
    PainelResource(
        'curriculum', 'skill', 'Currículo BNCC', 'fas fa-graduation-cap',
        list_fields=('code', 'axis', 'year', 'verification_status', 'status'),
        search_fields=('code', 'description'),
        order_by=('code',),
        site_help=(
            'Habilidades / códigos BNCC. Alimentam o alinhamento curricular e as ligações '
            'pedagógicas com atividades e kits.'
        ),
        site_urls=('/bncc-computacao/', '/academy/'),
    ),
    PainelResource(
        'curriculum', 'pedagogicallink', 'Currículo BNCC', 'fas fa-link',
        list_fields=('skill', 'activity', 'kit', 'learning_phase', 'is_proposed_association'),
        search_fields=(),
        order_by=('-id',),
        site_help=(
            'Associa habilidade ↔ atividade/kit/fase. Serve para rastrear alinhamento BNCC '
            'nas páginas pedagógicas e no material para redes de ensino.'
        ),
        site_urls=('/bncc-computacao/', '/academy/<slug>/'),
    ),
    # Institucional
    PainelResource(
        'institutional', 'teammember', 'Institucional', 'fas fa-user-friends',
        list_fields=('name', 'role', 'photo_ready', 'status', 'sort_order'),
        search_fields=('name', 'role'),
        order_by=('sort_order', 'id'),
        site_help='Equipe na página Quem somos (somente publicados).',
        site_urls=('/quem-somos/',),
    ),
    PainelResource(
        'institutional', 'award', 'Institucional', 'fas fa-trophy',
        list_fields=('title', 'year', 'is_verified', 'status', 'sort_order'),
        search_fields=('title',),
        order_by=('-year', 'sort_order'),
        site_help=(
            'Prêmios e reconhecimentos. Aparecem na home (até 2) e na página Ciência e inovação.'
        ),
        site_urls=('/', '/ciencia-e-inovacao/'),
    ),
    PainelResource(
        'institutional', 'event', 'Institucional', 'fas fa-calendar-check',
        list_fields=('title', 'event_date', 'location', 'is_planned', 'status'),
        search_fields=('title', 'location'),
        order_by=('-event_date',),
        site_help='Agenda de eventos na página Ciência e inovação (publicados).',
        site_urls=('/ciencia-e-inovacao/',),
    ),
    PainelResource(
        'institutional', 'newsitem', 'Institucional', 'fas fa-newspaper',
        list_fields=('title', 'status', 'published_at', 'sort_order'),
        search_fields=('title', 'summary'),
        order_by=('sort_order', '-published_at'),
        site_help='Notícias institucionais (quando a listagem estiver ativa no site).',
        site_urls=('/ciencia-e-inovacao/', '/quem-somos/'),
    ),
    PainelResource(
        'institutional', 'institutionalvalue', 'Institucional', 'fas fa-heart',
        list_fields=('title', 'status', 'sort_order'),
        search_fields=('title',),
        order_by=('sort_order', 'id'),
        site_help='Valores da organização na página Quem somos.',
        site_urls=('/quem-somos/',),
    ),
    PainelResource(
        'institutional', 'missionvision', 'Institucional', 'fas fa-eye',
        list_fields=('kind', 'title', 'status'),
        search_fields=('title', 'body'),
        order_by=('sort_order', 'id'),
        site_help='Blocos de missão, visão e origem na página Quem somos.',
        site_urls=('/quem-somos/',),
    ),
    # Comercial
    PainelResource(
        'commercial', 'interestrequest', 'Comercial', 'fas fa-handshake',
        list_fields=(
            'protocol', 'institution', 'responsible_name', 'objective',
            'status', 'city', 'state', 'created_at',
        ),
        search_fields=('protocol', 'institution', 'responsible_name', 'email', 'city'),
        exclude_fields=('created_at', 'updated_at', 'honeypot', 'ip_address', 'user_agent', 'protocol'),
        allow_add=False,
        order_by=('-created_at',),
        site_help=(
            'Leads do formulário público de interesse (contato / escolas e governos). '
            'Não são criados aqui — chegam pelo site. Use este painel para mudar status, '
            'anotar observações internas e acompanhar o histórico. Não aparece como página '
            'pública; é gestão comercial interna.'
        ),
        site_urls=('/contato/', '/para-escolas-e-governos/'),
    ),
]

_BY_KEY = {r.key: r for r in RESOURCES}


def get_resource(app_label, model_name):
    return _BY_KEY.get(f'{app_label}.{model_name}'.lower())


def grouped_resources():
    groups = {}
    for res in RESOURCES:
        groups.setdefault(res.group, []).append(res)
    return groups
