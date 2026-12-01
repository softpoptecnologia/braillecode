from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, render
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
    return render(
        request,
        'pages/bncc.html',
        {
            'page': page,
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
    return render(
        request,
        'pages/science.html',
        {
            'page': page,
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
