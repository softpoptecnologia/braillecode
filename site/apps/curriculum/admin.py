from django.contrib import admin

from .models import CurriculumAxis, PedagogicalLink, SchoolStage, SchoolYear, Skill


class SchoolYearInline(admin.TabularInline):
    model = SchoolYear
    extra = 0


@admin.register(SchoolStage)
class SchoolStageAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'status', 'sort_order')
    inlines = [SchoolYearInline]
    list_editable = ('status', 'sort_order')


@admin.register(SchoolYear)
class SchoolYearAdmin(admin.ModelAdmin):
    list_display = ('name', 'stage', 'code', 'status', 'sort_order')
    list_filter = ('stage', 'status')


@admin.register(CurriculumAxis)
class CurriculumAxisAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'sort_order')
    list_editable = ('status', 'sort_order')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('code', 'axis', 'year', 'verification_status', 'status')
    list_filter = ('axis', 'verification_status', 'status', 'year')
    search_fields = ('code', 'description', 'knowledge_object')


@admin.register(PedagogicalLink)
class PedagogicalLinkAdmin(admin.ModelAdmin):
    list_display = ('skill', 'activity', 'kit', 'learning_phase', 'is_proposed_association')
    list_filter = ('is_proposed_association', 'skill__axis')
    autocomplete_fields = ()
