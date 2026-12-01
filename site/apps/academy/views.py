from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from apps.catalog.models import Kit, LearningPhase
from apps.cms.models import PageContent
from apps.curriculum.models import CurriculumAxis, SchoolStage, SchoolYear, Skill

from .models import Activity, MiniVideo, VideoCategory


def published(qs):
    return qs.filter(status='published')


def academy_home(request):
    page = published(PageContent.objects.filter(slug='academy')).first()
    activities = _filter_activities(request)
    videos = published(
        MiniVideo.objects.select_related('category').filter(is_media_ready=True)
    )
    return render(
        request,
        'pages/academy.html',
        {
            'page': page,
            'activities': activities,
            'videos': videos,
            'categories': published(VideoCategory.objects.all()),
            'filters': _filter_choices(),
            'active_filters': request.GET,
            'result_count': activities.count(),
        },
    )


def activity_detail(request, slug):
    activity = get_object_or_404(
        published(
            Activity.objects.select_related(
                'school_stage',
                'school_year',
                'kit',
                'learning_phase',
                'video',
            ).prefetch_related('skills', 'curriculum_axes')
        ),
        slug=slug,
    )
    base_related = published(
        Activity.objects.exclude(pk=activity.pk).select_related('learning_phase')
    )
    related = []
    if activity.learning_phase_id:
        related = list(base_related.filter(learning_phase_id=activity.learning_phase_id)[:3])
    if len(related) < 3:
        extra_ids = {item.pk for item in related}
        related.extend(
            list(base_related.exclude(pk__in=extra_ids)[: 3 - len(related)])
        )
    return render(
        request,
        'pages/activity_detail.html',
        {
            'activity': activity,
            'related': related,
        },
    )


def _filter_choices():
    return {
        'stages': published(SchoolStage.objects.all()),
        'years': published(SchoolYear.objects.select_related('stage')),
        'kits': published(Kit.objects.all()),
        'phases': published(LearningPhase.objects.all()),
        'levels': Activity.Level.choices,
        'modalities': Activity.Modality.choices,
        'axes': published(CurriculumAxis.objects.all()),
        'skills': published(Skill.objects.all()),
    }


def _filter_activities(request):
    get = request.GET
    qs = published(
        Activity.objects.select_related(
            'school_stage',
            'school_year',
            'kit',
            'learning_phase',
        )
    )
    if stage := get.get('stage'):
        qs = qs.filter(school_stage_id=stage)
    if year := get.get('year'):
        qs = qs.filter(school_year_id=year)
    if kit := get.get('kit'):
        qs = qs.filter(kit_id=kit)
    if phase := get.get('phase'):
        qs = qs.filter(learning_phase_id=phase)
    if level := get.get('level'):
        qs = qs.filter(level=level)
    if modality := get.get('modality'):
        qs = qs.filter(modality=modality)
    if axis := get.get('axis'):
        qs = qs.filter(curriculum_axes__id=axis)
    if skill := get.get('skill'):
        qs = qs.filter(skills__id=skill)
    if accessibility := get.get('accessibility'):
        qs = qs.filter(accessibility_tags__icontains=accessibility)
    if duration := get.get('duration'):
        if duration == 'short':
            qs = qs.filter(duration_minutes__lte=25)
        elif duration == 'medium':
            qs = qs.filter(duration_minutes__gt=25, duration_minutes__lte=40)
        elif duration == 'long':
            qs = qs.filter(duration_minutes__gt=40)
    if q := get.get('q'):
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(summary__icontains=q)
            | Q(topic__icontains=q)
            | Q(objectives__icontains=q)
        )
    return qs.distinct()
