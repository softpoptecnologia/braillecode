from django.contrib import admin

from .models import Activity, LearningTrail, MiniVideo, VideoCategory


@admin.register(VideoCategory)
class VideoCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'sort_order')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('status', 'sort_order')


@admin.register(MiniVideo)
class MiniVideoAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_media_ready', 'status', 'sort_order')
    list_filter = ('category', 'is_media_ready', 'status')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'summary', 'transcript')


@admin.register(LearningTrail)
class LearningTrailAdmin(admin.ModelAdmin):
    list_display = ('title', 'level', 'status', 'sort_order')
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'modality',
        'level',
        'duration_minutes',
        'kit',
        'status',
        'sort_order',
    )
    list_filter = (
        'status',
        'modality',
        'level',
        'school_stage',
        'learning_phase',
        'kit',
    )
    search_fields = ('title', 'summary', 'objectives', 'topic')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('curriculum_axes', 'skills', 'trails')
    list_editable = ('status', 'sort_order')
