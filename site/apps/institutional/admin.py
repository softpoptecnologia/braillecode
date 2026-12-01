from django.contrib import admin

from .models import (
    Award,
    Event,
    InstitutionalValue,
    MissionVision,
    NewsItem,
    TeamMember,
)


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'photo_ready', 'status', 'sort_order')
    list_editable = ('status', 'sort_order')


@admin.register(Award)
class AwardAdmin(admin.ModelAdmin):
    list_display = ('title', 'year', 'is_verified', 'status', 'sort_order')
    list_filter = ('is_verified', 'status')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_date', 'location', 'is_planned', 'status')
    list_filter = ('is_planned', 'status')


@admin.register(NewsItem)
class NewsItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'published_at', 'sort_order')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'summary', 'body')


@admin.register(InstitutionalValue)
class InstitutionalValueAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'sort_order')
    list_editable = ('status', 'sort_order')


@admin.register(MissionVision)
class MissionVisionAdmin(admin.ModelAdmin):
    list_display = ('kind', 'title', 'status')
    list_filter = ('kind', 'status')
