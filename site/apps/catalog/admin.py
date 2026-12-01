from django.contrib import admin

from .models import Kit, KitImage, LearningPhase, ProductLine


class KitImageInline(admin.TabularInline):
    model = KitImage
    extra = 0


@admin.register(ProductLine)
class ProductLineAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_research_line', 'status', 'sort_order')
    list_filter = ('status', 'is_research_line')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('status', 'sort_order')


@admin.register(LearningPhase)
class LearningPhaseAdmin(admin.ModelAdmin):
    list_display = ('name', 'focus', 'is_available_now', 'status', 'sort_order')
    list_filter = ('status', 'is_available_now')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('status', 'sort_order')


@admin.register(Kit)
class KitAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'product_line',
        'commercial_status',
        'highlight_existing',
        'status',
        'sort_order',
    )
    list_filter = ('status', 'commercial_status', 'product_line', 'highlight_existing')
    search_fields = ('name', 'summary', 'description')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('learning_phases',)
    inlines = [KitImageInline]
    list_editable = ('status', 'sort_order', 'highlight_existing')


@admin.register(KitImage)
class KitImageAdmin(admin.ModelAdmin):
    list_display = ('title', 'kit', 'is_placeholder', 'status')
    list_filter = ('is_placeholder', 'status')
