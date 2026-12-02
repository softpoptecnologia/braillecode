from django.contrib import admin

from .models import (
    Banner,
    CTABlock,
    FAQ,
    HomeSection,
    MediaAsset,
    PageContent,
    SiteSettings,
)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Identidade', {'fields': ('site_name', 'tagline', 'support_sentence', 'footer_text')}),
        ('Contato', {'fields': ('contact_email', 'whatsapp_number', 'whatsapp_default_message')}),
        ('Privacidade e a11y', {'fields': ('privacy_summary', 'show_accessibility_toolbar')}),
        ('Traduções (JSON)', {'fields': ('i18n',), 'classes': ('collapse',)}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(HomeSection)
class HomeSectionAdmin(admin.ModelAdmin):
    list_display = ('key', 'title', 'status', 'is_featured', 'sort_order')
    list_filter = ('status', 'key')
    list_editable = ('status', 'is_featured', 'sort_order')
    search_fields = ('title', 'subtitle', 'body')
    prepopulated_fields = {}
    fields = (
        'key', 'eyebrow', 'title', 'subtitle', 'body',
        'primary_cta_label', 'primary_cta_url', 'secondary_cta_label', 'secondary_cta_url',
        'media_slot_label', 'status', 'is_featured', 'sort_order', 'i18n',
    )


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'tone', 'status', 'sort_order')
    list_filter = ('status', 'tone')
    list_editable = ('status', 'sort_order')


@admin.register(CTABlock)
class CTABlockAdmin(admin.ModelAdmin):
    list_display = ('title', 'button_label', 'page_slug', 'status', 'sort_order')
    list_filter = ('status',)
    list_editable = ('status', 'sort_order')


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'status', 'sort_order')
    list_filter = ('status', 'category')
    search_fields = ('question', 'answer')


@admin.register(MediaAsset)
class MediaAssetAdmin(admin.ModelAdmin):
    list_display = ('title', 'media_type', 'is_ready', 'status', 'slot_key')
    list_filter = ('media_type', 'is_ready', 'status')
    search_fields = ('title', 'slot_key', 'alt_text')


@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'status', 'sort_order')
    list_filter = ('status',)
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'lead', 'body')
