import csv

from django.contrib import admin, messages
from django.http import HttpResponse
from django.utils.html import format_html

from .models import InterestRequest, InterestStatusHistory


class InterestStatusHistoryInline(admin.TabularInline):
    model = InterestStatusHistory
    extra = 0
    readonly_fields = ('from_status', 'to_status', 'note', 'changed_by', 'created_at')
    can_delete = False


@admin.register(InterestRequest)
class InterestRequestAdmin(admin.ModelAdmin):
    list_display = (
        'protocol',
        'institution',
        'responsible_name',
        'objective',
        'status',
        'city',
        'state',
        'created_at',
    )
    list_filter = ('status', 'objective', 'institution_type', 'state', 'created_at')
    search_fields = (
        'protocol',
        'institution',
        'responsible_name',
        'email',
        'city',
        'message',
    )
    readonly_fields = (
        'protocol',
        'created_at',
        'updated_at',
        'ip_address',
        'user_agent',
        'honeypot',
    )
    inlines = [InterestStatusHistoryInline]
    actions = ['export_as_csv', 'mark_in_review']
    date_hierarchy = 'created_at'
    list_editable = ('status',)

    fieldsets = (
        ('Protocolo', {'fields': ('protocol', 'status', 'created_at', 'updated_at')}),
        (
            'Instituição',
            {
                'fields': (
                    'responsible_name',
                    'institution',
                    'role',
                    'institution_type',
                    'city',
                    'state',
                    'email',
                    'phone',
                )
            },
        ),
        (
            'Interesse',
            {
                'fields': (
                    'kit_interest',
                    'estimated_classes',
                    'objective',
                    'message',
                    'privacy_accepted',
                )
            },
        ),
        ('Gestão interna', {'fields': ('internal_notes',)}),
        (
            'Metadados técnicos',
            {'classes': ('collapse',), 'fields': ('ip_address', 'user_agent', 'honeypot')},
        ),
    )

    def save_model(self, request, obj, form, change):
        old_status = None
        if change and obj.pk:
            old = InterestRequest.objects.filter(pk=obj.pk).values_list('status', flat=True).first()
            old_status = old
        super().save_model(request, obj, form, change)
        if change and old_status and old_status != obj.status:
            InterestStatusHistory.objects.create(
                interest=obj,
                from_status=old_status,
                to_status=obj.status,
                note='Alteração via CMS',
                changed_by=request.user,
            )

    @admin.action(description='Marcar como Em análise')
    def mark_in_review(self, request, queryset):
        updated = 0
        for item in queryset:
            if item.status != InterestRequest.Status.REVIEW:
                InterestStatusHistory.objects.create(
                    interest=item,
                    from_status=item.status,
                    to_status=InterestRequest.Status.REVIEW,
                    note='Ação em lote',
                    changed_by=request.user,
                )
                item.status = InterestRequest.Status.REVIEW
                item.save(update_fields=['status', 'updated_at'])
                updated += 1
        self.message_user(request, f'{updated} solicitação(ões) atualizada(s).', messages.SUCCESS)

    @admin.action(description='Exportar CSV (autorizados)')
    def export_as_csv(self, request, queryset):
        if not (
            request.user.is_superuser
            or request.user.has_perm('commercial.export_interestrequest')
        ):
            self.message_user(
                request,
                'Sem permissão para exportar dados comerciais.',
                messages.ERROR,
            )
            return None
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="braillecode-interesses.csv"'
        writer = csv.writer(response)
        writer.writerow(
            [
                'protocolo',
                'instituição',
                'responsável',
                'email',
                'telefone',
                'cidade',
                'uf',
                'objetivo',
                'status',
                'criado_em',
            ]
        )
        for row in queryset:
            writer.writerow(
                [
                    row.protocol,
                    row.institution,
                    row.responsible_name,
                    row.email,
                    row.phone,
                    row.city,
                    row.state,
                    row.get_objective_display(),
                    row.get_status_display(),
                    row.created_at.isoformat(),
                ]
            )
        return response

    def protocol_link(self, obj):
        return format_html('<strong>{}</strong>', obj.protocol)
