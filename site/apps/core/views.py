from django.conf import settings
from django.db.models import Prefetch
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import translate_url
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import activate
from django.views.decorators.http import require_GET
from django.views.generic import TemplateView

from apps.academy.models import Activity
from apps.catalog.models import Kit, LearningPhase
from apps.cms.models import Banner, CTABlock, FAQ, HomeSection, PageContent
from apps.curriculum.models import CurriculumAxis, Skill
from apps.institutional.models import (
    Award,
    Event,
    InstitutionalValue,
    MissionVision,
    TeamMember,
)
from apps.commercial.forms import InterestRequestForm


def published(qs):
    return qs.filter(status='published')


@require_GET
def set_language(request, lang_code):
    """Troca de idioma via GET — mais confiável no navegador que o POST do Django."""
    allowed = {code for code, _name in settings.LANGUAGES}
    if lang_code not in allowed:
        return HttpResponseRedirect('/')

    activate(lang_code)
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = '/'
    try:
        next_url = translate_url(next_url, lang_code)
    except Exception:
        pass

    response = HttpResponseRedirect(next_url)
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        lang_code,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path=settings.LANGUAGE_COOKIE_PATH,
        samesite=getattr(settings, 'LANGUAGE_COOKIE_SAMESITE', 'Lax'),
    )
    return response


class HomeView(TemplateView):
    template_name = 'pages/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        sections = {
            s.key: s
            for s in published(HomeSection.objects.all())
        }
        ctx.update(
            {
                'sections': sections,
                'banners': published(Banner.objects.all())[:3],
                'kits': published(Kit.objects.select_related('product_line'))[:6],
                'phases': published(LearningPhase.objects.all()),
                'activities': published(Activity.objects.select_related(
                    'school_stage', 'kit', 'learning_phase'
                ))[:6],
                'axes': published(CurriculumAxis.objects.all()),
                'awards': published(Award.objects.all())[:2],
                'ctas': published(CTABlock.objects.filter(page_slug__in=['', 'home'])),
                'faqs': published(FAQ.objects.all())[:6],
            }
        )
        return ctx


class StaticCMSPageView(TemplateView):
    template_name = 'pages/cms_page.html'
    page_slug = ''
    extra_context_builder = None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        page = published(PageContent.objects.filter(slug=self.page_slug)).first()
        ctx['page'] = page
        ctx['page_slug'] = self.page_slug
        if self.extra_context_builder:
            ctx.update(self.extra_context_builder())
        return ctx


def how_it_works(request):
    page = published(PageContent.objects.filter(slug='como-funciona')).first()
    return render(
        request,
        'pages/how_it_works.html',
        {
            'page': page,
            'phases': published(LearningPhase.objects.all()),
            'kits': published(Kit.objects.select_related('product_line').filter(
                highlight_existing=True
            ))[:1],
        },
    )


def learning_journey(request):
    page = published(PageContent.objects.filter(slug='jornada-de-aprendizagem')).first()
    return render(
        request,
        'pages/learning_journey.html',
        {
            'page': page,
            'phases': published(LearningPhase.objects.all()),
        },
    )


def bncc_page(request):
    page = published(PageContent.objects.filter(slug='bncc-computacao')).first()
    bncc_examples = [
        {
            'axis': 'Pensamento computacional',
            'title': 'Sequência com blocos táteis',
            'body': (
                'O estudante monta um algoritmo do dia a dia com peças físicas e Braille. '
                'A ordem dos blocos é a ordem da execução — base para redes públicas.'
            ),
            'practice': 'Atividade desplugada em 20 minutos, inclusive sem laboratório.',
            'skill': 'EF01CO02 · sequências de passos no cotidiano',
            'tone': '#ffe18a',
            'blocks': [
                {'label': 'INÍCIO', 'caption': 'partida', 'pattern': 'inicio', 'color': '#ffe18a'},
                {'label': 'ANDAR', 'caption': 'ação', 'pattern': 'acordar', 'color': '#b8ead6'},
                {'label': 'FIM', 'caption': 'objetivo', 'pattern': 'escola', 'color': '#c5d8ff'},
            ],
        },
        {
            'axis': 'Mundo digital',
            'title': 'Do bloco físico à representação',
            'body': (
                'A mesma lógica montada com as mãos ganha uma representação digital simples. '
                'O kit continua no centro; o digital confirma a leitura.'
            ),
            'practice': 'Percurso híbrido para anos iniciais e formação docente.',
            'skill': 'EF01CO05 · diferentes codificações da informação',
            'tone': '#c5d8ff',
            'blocks': [
                {'label': 'A ← 5', 'caption': 'valor', 'pattern': 'a', 'color': '#c5d8ff'},
                {'label': 'SAÍDA', 'caption': 'mensagem', 'pattern': 'print', 'color': '#ffd0ab'},
                {'label': 'print(A)', 'caption': 'código', 'pattern': 'equal', 'color': '#ddd0ff'},
            ],
        },
        {
            'axis': 'Cultura digital',
            'title': 'Decidir e colaborar em grupo',
            'body': (
                'Blocos SE/SENÃO transformam a decisão em encruzilhada compartilhada. '
                'Turmas mistas ensaiam cidadania digital com turnos, escuta e escolha.'
            ),
            'practice': 'Trabalho em duplas / AEE e sala regular no mesmo desafio.',
            'skill': 'Colaboração, participação e uso responsável da tecnologia',
            'tone': '#ddd0ff',
            'blocks': [
                {'label': 'A > B', 'caption': 'pergunta', 'pattern': 'equal', 'color': '#fff1c8'},
                {'label': 'SE', 'caption': 'verdadeiro', 'pattern': 'se', 'color': '#b8ead6'},
                {'label': 'SENÃO', 'caption': 'alternativo', 'pattern': 'c', 'color': '#ffd6e3'},
            ],
        },
    ]
    return render(
        request,
        'pages/bncc.html',
        {
            'page': page,
            'bncc_examples': bncc_examples,
            'axes': published(CurriculumAxis.objects.prefetch_related(
                Prefetch(
                    'skills',
                    queryset=published(Skill.objects.select_related('year')),
                )
            )),
            'skills': published(Skill.objects.select_related('axis', 'year')),
        },
    )


def unplugged_page(request):
    page = published(PageContent.objects.filter(slug='computacao-desplugada')).first()
    activities = published(
        Activity.objects.filter(modality=Activity.Modality.UNPLUGGED)
    )[:8]
    return render(
        request,
        'pages/unplugged.html',
        {'page': page, 'activities': activities},
    )


def inclusion_page(request):
    page = published(PageContent.objects.filter(slug='educacao-inclusiva')).first()
    return render(request, 'pages/inclusion.html', {'page': page})


def educators_page(request):
    page = published(PageContent.objects.filter(slug='para-educadores')).first()
    activities = published(Activity.objects.all())[:9]
    return render(
        request,
        'pages/educators.html',
        {'page': page, 'activities': activities, 'faqs': published(FAQ.objects.all())[:8]},
    )


def institutions_page(request):
    page = published(PageContent.objects.filter(slug='para-escolas-e-governos')).first()
    return render(
        request,
        'pages/institutions.html',
        {
            'page': page,
            'kits': published(Kit.objects.select_related('product_line')),
            'ctas': published(CTABlock.objects.filter(page_slug__in=['', 'instituicoes'])),
            'form': InterestRequestForm(),
        },
    )


def science_page(request):
    page = published(PageContent.objects.filter(slug='ciencia-e-inovacao')).first()
    timeline = [
        {
            'when': '2023',
            'phase': 'Concepção',
            'title': 'A ideia nasce na escola pública',
            'body': (
                'No Laboratório Espaço Cria e Clube de Robótica Suassuna, na ETE Ariano Vilar '
                'Suassuna (Garanhuns/PE), surge a BrailleCode: tornar o ensino de computação '
                'concreto, acessível e compartilhado — especialmente para estudantes cegos, '
                'com baixa visão e turmas do ensino regular.'
            ),
            'place': 'ETE Ariano Vilar Suassuna · Garanhuns/PE',
            'highlight': False,
        },
        {
            'when': '2023 — 2024',
            'phase': 'Design pedagógico',
            'title': 'Usabilidade tátil e validação em sala',
            'body': (
                'Estudos de usabilidade tátil, contraste e sequências lógicas; ajuste das peças '
                'físicas com células Braille; e validação de percursos desplugados que funcionam '
                'mesmo sem laboratório de informática.'
            ),
            'place': 'Design pedagógico · validação escolar',
            'highlight': False,
        },
        {
            'when': '2024 — 2025',
            'phase': 'Educação',
            'title': 'Atuação no ensino de computação',
            'body': (
                'A proposta avança para a sala de aula: algoritmos manipuláveis, alinhamento '
                'à BNCC Computação, formação de educadores e atividades que unem pensamento '
                'computacional, inclusão e aprendizagem prática.'
            ),
            'place': 'Ensino regular · formação docente',
            'highlight': False,
        },
        {
            'when': '2025',
            'phase': 'Educação assistiva',
            'title': 'Ampliação para a educação assistiva e o AEE',
            'body': (
                'A atuação se amplia para contextos de educação assistiva e Atendimento '
                'Educacional Especializado: experiências compartilhadas por toque, visão e '
                'áudio, com recursos táteis e sonoros que respeitam diferentes formas de aprender.'
            ),
            'place': 'AEE · tecnologia assistiva educacional',
            'highlight': False,
        },
        {
            'when': '15 de dezembro de 2025',
            'phase': 'Reconhecimento',
            'title': '1º lugar no Ideathon da UPE',
            'body': (
                'Primeiro lugar no Ideathon da Universidade de Pernambuco — consolidação pública '
                'da proposta de kits físicos, Braille e computação inclusiva.'
            ),
            'place': 'Universidade de Pernambuco',
            'highlight': True,
        },
        {
            'when': '2026',
            'phase': 'Expansão',
            'title': 'Ciência Jovem e redes de ensino',
            'body': (
                'Reconhecimento na Ciência Jovem 2026 e expansão institucional: diálogo com '
                'escolas, secretarias e programas de inclusão para levar a BrailleCode a mais '
                'turmas e territórios.'
            ),
            'place': 'Brasil · redes de educação',
            'highlight': False,
        },
    ]
    return render(
        request,
        'pages/science.html',
        {
            'page': page,
            'timeline': timeline,
            'awards': published(Award.objects.all()),
            'events': published(Event.objects.all()),
        },
    )


def about_page(request):
    page = published(PageContent.objects.filter(slug='quem-somos')).first()
    return render(
        request,
        'pages/about.html',
        {
            'page': page,
            'mission_blocks': published(MissionVision.objects.all()),
            'values': published(InstitutionalValue.objects.all()),
            'team': published(TeamMember.objects.all()),
        },
    )


def privacy_page(request):
    page = published(PageContent.objects.filter(slug='privacidade')).first()
    return render(request, 'pages/privacy.html', {'page': page})


def demos_page(request):
    page = published(PageContent.objects.filter(slug='demonstracoes')).first()
    return render(request, 'pages/demos.html', {'page': page})


def app_page(request):
    page = published(PageContent.objects.filter(slug='aplicativo')).first()
    return render(request, 'pages/app.html', {'page': page})
