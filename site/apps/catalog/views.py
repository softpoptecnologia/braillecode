from django.shortcuts import get_object_or_404, render

from apps.cms.models import CTABlock, PageContent

from .models import Kit, LearningPhase, ProductLine


def published(qs):
    return qs.filter(status='published')


def kit_list(request):
    page = published(PageContent.objects.filter(slug='nossos-kits')).first()
    kits = published(Kit.objects.select_related('product_line'))
    lines = published(ProductLine.objects.all())
    return render(
        request,
        'pages/kits.html',
        {
            'page': page,
            'kits': kits,
            'lines': lines,
            'ctas': published(CTABlock.objects.filter(page_slug__in=['', 'kits'])),
        },
    )


KIT_SHOWCASES = {
    'braillecode-start': {
        'includes': [
            'Blocos de padrões, formas e primeiras sequências com Braille',
            'Cartões táteis para rotinas e classificação',
            'Guia do professor com 4 missões introdutórias',
            'Orientação para uso em sala regular e AEE',
        ],
        'bncc': [
            'Pensamento computacional — padrões e sequências',
            'EF01CO01 · organização e padrões',
            'EF01CO02 · sequências do cotidiano',
        ],
        'blocks': [
            {'label': '●', 'caption': 'padrão', 'pattern': 'a', 'color': '#ffe18a'},
            {'label': '■', 'caption': 'forma', 'pattern': 'b', 'color': '#ffd6e3'},
            {'label': '1→2', 'caption': 'sequência', 'pattern': 'inicio', 'color': '#b8ead6'},
        ],
    },
    'braillecode-logic': {
        'includes': [
            'Blocos de algoritmo: início, ação, condição SE/SENÃO e fim',
            'Peças de atribuição e comparação com Braille',
            'Roteiros de missão para decisões e variáveis',
            'Integração com o ecossistema digital da solução',
        ],
        'bncc': [
            'Pensamento computacional — algoritmos e decisões',
            'Mundo digital — representação da informação',
            'EF01CO03 · criar e reorganizar algoritmos',
        ],
        'blocks': [
            {'label': 'INÍCIO', 'caption': 'partida', 'pattern': 'inicio', 'color': '#ffe18a'},
            {'label': 'A ← B', 'caption': 'atribuir', 'pattern': 'a', 'color': '#c5d8ff'},
            {'label': 'SE', 'caption': 'decidir', 'pattern': 'se', 'color': '#b8ead6'},
            {'label': 'FIM', 'caption': 'objetivo', 'pattern': 'print', 'color': '#ffd0ab'},
        ],
    },
    'braillecode-access': {
        'includes': [
            'Ampliação tátil, visual e sonora dos blocos base',
            'Marcadores de alto contraste e texturas distintas',
            'Sugestões de percursos compartilhados (duplas mistas)',
            'Checklist de acessibilidade para a aula',
        ],
        'bncc': [
            'Cultura digital — participação e colaboração',
            'Acessibilidade como parte da arquitetura pedagógica',
            'Uso responsável e inclusivo da tecnologia',
        ],
        'blocks': [
            {'label': '⠃', 'caption': 'Braille', 'pattern': 'b', 'color': '#b8ead6'},
            {'label': 'Aa', 'caption': 'visual', 'pattern': 'a', 'color': '#c5d8ff'},
            {'label': '♪', 'caption': 'sonoro', 'pattern': 'cafe', 'color': '#fff1c8'},
        ],
    },
    'braillecode-advanced': {
        'includes': [
            'Blocos avançados para expressões e projetos',
            'Ponte pedagógica entre montagem física e código',
            'Missões híbridas da Academy',
            'Roteiro de comparação físico ↔ digital',
        ],
        'bncc': [
            'Mundo digital — do físico ao simbólico',
            'Pensamento computacional — projetos autorais',
            'Cultura digital — produção colaborativa',
        ],
        'blocks': [
            {'label': '{ }', 'caption': 'estrutura', 'pattern': 'se', 'color': '#ffd0ab'},
            {'label': 'Py', 'caption': 'código', 'pattern': 'print', 'color': '#c5d8ff'},
            {'label': 'print', 'caption': 'saída', 'pattern': 'equal', 'color': '#ddd0ff'},
        ],
    },
    'braillecode-neuro': {
        'includes': [
            'Linha de pesquisa educacional (sem alegação terapêutica)',
            'Sequências previsíveis e graduais para investigação',
            'Participação de especialistas e escolas parceiras',
            'Protocolo de estudo e ética pedagógica',
        ],
        'bncc': [
            'Investigação pedagógica em contextos de inclusão',
            'Personalização sensorial com evidência e cuidado ético',
        ],
        'blocks': [
            {'label': '1', 'caption': 'passo', 'pattern': 'inicio', 'color': '#ddd0ff'},
            {'label': '2', 'caption': 'passo', 'pattern': 'a', 'color': '#e9e5ff'},
            {'label': '3', 'caption': 'passo', 'pattern': 'escola', 'color': '#c5d8ff'},
        ],
    },
}


def kit_detail(request, slug):
    kit = get_object_or_404(
        published(Kit.objects.select_related('product_line').prefetch_related(
            'learning_phases',
            'images',
            'activities',
        )),
        slug=slug,
    )
    related = published(
        Kit.objects.select_related('product_line').exclude(pk=kit.pk)
    )[:3]
    activities = [
        activity
        for activity in kit.activities.all()
        if activity.status == 'published'
    ][:6]
    return render(
        request,
        'pages/kit_detail.html',
        {
            'kit': kit,
            'related': related,
            'phases': kit.learning_phases.filter(status='published'),
            'activities': activities,
            'showcase': KIT_SHOWCASES.get(kit.slug, {}),
        },
    )
