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
    return render(
        request,
        'pages/kit_detail.html',
        {
            'kit': kit,
            'related': related,
            'phases': kit.learning_phases.filter(status='published'),
        },
    )
