from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import DeleteView, FormView, TemplateView, View

from apps.academy.models import Activity
from apps.catalog.models import Kit
from apps.cms.models import PageContent, SiteSettings
from apps.commercial.models import InterestRequest, InterestStatusHistory
from apps.painel.forms import FIELD_LABELS_PT, build_model_form
from apps.painel.registry import get_resource, grouped_resources


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = reverse_lazy('painel:login')

    def test_func(self):
        return self.request.user.is_active and self.request.user.is_staff

    def handle_no_permission(self):
        if self.request.user.is_authenticated and not self.request.user.is_staff:
            messages.error(self.request, 'Acesso restrito à equipe BrailleCode.')
            return redirect('painel:login')
        return super().handle_no_permission()


class PainelContextMixin:
    def get_painel_context(self):
        return {
            'painel_groups': grouped_resources(),
            'painel_user': self.request.user,
        }

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(self.get_painel_context())
        return ctx


class PainelLoginView(auth_views.LoginView):
    template_name = 'painel/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse('painel:dashboard')

    def form_valid(self, form):
        user = form.get_user()
        if not user.is_staff:
            form.add_error(None, 'Este usuário não tem acesso ao painel.')
            return self.form_invalid(form)
        return super().form_valid(form)


class PainelLogoutView(auth_views.LogoutView):
    next_page = reverse_lazy('painel:login')


class DashboardView(StaffRequiredMixin, PainelContextMixin, TemplateView):
    template_name = 'painel/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'stat_kits': Kit.objects.count(),
            'stat_activities': Activity.objects.count(),
            'stat_leads_new': InterestRequest.objects.filter(status='new').count(),
            'stat_pages': PageContent.objects.filter(status='published').count(),
            'recent_leads': InterestRequest.objects.all()[:8],
            'site_settings': SiteSettings.load(),
        })
        return ctx


class GuideView(StaffRequiredMixin, PainelContextMixin, TemplateView):
    template_name = 'painel/guide.html'


def _resolve_resource(app_label, model_name):
    res = get_resource(app_label, model_name)
    if not res:
        raise Http404('Recurso não encontrado no painel.')
    return res


def _format_list_value(obj, name):
    """Formata valor de coluna da listagem em português legível."""
    display_method = getattr(obj, f'get_{name}_display', None)
    if callable(display_method):
        return display_method()

    val = getattr(obj, name, '')
    if val is None:
        return '—'
    if isinstance(val, bool):
        return 'Sim' if val else 'Não'
    if hasattr(val, 'all'):
        return ', '.join(str(x) for x in val.all()[:5]) or '—'
    if hasattr(val, 'strftime'):
        try:
            return val.strftime('%d/%m/%Y %H:%M')
        except Exception:
            return val.strftime('%d/%m/%Y')
    return val


class ResourceMixin(StaffRequiredMixin, PainelContextMixin):
    def setup_resource(self, **kwargs):
        self.resource = _resolve_resource(kwargs['app_label'], kwargs['model_name'])
        self.model = self.resource.get_model()

    def dispatch(self, request, *args, **kwargs):
        self.setup_resource(**kwargs)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = self.model.objects.all()
        if self.resource.order_by:
            qs = qs.order_by(*self.resource.order_by)
        return qs

    def user_can(self, action: str) -> bool:
        opts = self.model._meta
        codename = f'{action}_{opts.model_name}'
        return (
            self.request.user.is_superuser
            or self.request.user.has_perm(f'{opts.app_label}.{codename}')
        )

    def get_admin_change_url(self, obj=None):
        opts = self.model._meta
        if obj is None:
            return reverse(f'admin:{opts.app_label}_{opts.model_name}_changelist')
        return reverse(f'admin:{opts.app_label}_{opts.model_name}_change', args=[obj.pk])

    def resource_context(self, **extra):
        data = {
            'resource': self.resource,
            'model_meta': self.model._meta,
            'admin_changelist_url': self.get_admin_change_url(),
        }
        data.update(extra)
        return data


class ResourceListView(ResourceMixin, TemplateView):
    template_name = 'painel/list.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        q = (self.request.GET.get('q') or '').strip()
        qs = self.get_queryset()
        if q and self.resource.search_fields:
            query = Q()
            for field in self.resource.search_fields:
                query |= Q(**{f'{field}__icontains': q})
            qs = qs.filter(query)

        paginator = Paginator(qs, 25)
        page = paginator.get_page(self.request.GET.get('page'))

        list_fields = self.resource.list_fields or tuple(
            f.name for f in self.model._meta.fields[:5]
        )
        field_labels = []
        for name in list_fields:
            if name in FIELD_LABELS_PT:
                field_labels.append(FIELD_LABELS_PT[name])
                continue
            try:
                field_labels.append(self.model._meta.get_field(name).verbose_name)
            except Exception:
                field_labels.append(name)

        rows = []
        for obj in page.object_list:
            values = []
            for name in list_fields:
                values.append(_format_list_value(obj, name))
            rows.append({'obj': obj, 'values': values})

        can_add = self.resource.allow_add and self.user_can('add')
        if self.model is SiteSettings and SiteSettings.objects.exists():
            can_add = False

        ctx.update(self.resource_context(
            q=q,
            page_obj=page,
            list_fields=list_fields,
            field_labels=field_labels,
            rows=rows,
            can_add=can_add,
            can_change=self.user_can('change'),
            can_delete=self.resource.allow_delete and self.user_can('delete'),
        ))
        return ctx


class ResourceFormView(ResourceMixin, FormView):
    template_name = 'painel/form.html'
    object = None

    def _prepare_object(self):
        pk = self.kwargs.get('pk')
        self.object = None
        if pk:
            self.object = get_object_or_404(self.get_queryset(), pk=pk)
            if not self.user_can('change'):
                messages.error(self.request, 'Sem permissão para editar.')
                return redirect('painel:list', self.resource.app_label, self.resource.model_name)
            return None
        if not self.resource.allow_add or not self.user_can('add'):
            messages.error(self.request, 'Sem permissão para criar.')
            return redirect('painel:list', self.resource.app_label, self.resource.model_name)
        if self.model is SiteSettings and SiteSettings.objects.exists():
            return redirect(
                'painel:edit',
                self.resource.app_label,
                self.resource.model_name,
                SiteSettings.objects.get().pk,
            )
        return None

    def get(self, request, *args, **kwargs):
        redirected = self._prepare_object()
        if redirected:
            return redirected
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        redirected = self._prepare_object()
        if redirected:
            return redirected
        return super().post(request, *args, **kwargs)

    def get_form_class(self):
        exclude = list(self.resource.exclude_fields)
        for f in self.model._meta.fields:
            if not f.editable and f.name not in exclude:
                exclude.append(f.name)
        return build_model_form(self.model, exclude=tuple(exclude))

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.object is not None:
            kwargs['instance'] = self.object
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        is_create = self.object is None
        history = []
        if self.object and self.model is InterestRequest:
            history = InterestStatusHistory.objects.filter(
                interest=self.object,
            ).order_by('-created_at')[:20]
        ctx.update(self.resource_context(
            object=self.object,
            is_create=is_create,
            admin_object_url=self.get_admin_change_url(self.object) if self.object else None,
            status_history=history,
        ))
        return ctx

    def form_valid(self, form):
        old_status = None
        if self.object and self.model is InterestRequest:
            old_status = self.object.status
        obj = form.save()
        if self.model is InterestRequest and old_status and old_status != obj.status:
            InterestStatusHistory.objects.create(
                interest=obj,
                from_status=old_status,
                to_status=obj.status,
                note='Alterado pelo painel AdminLTE',
                changed_by=self.request.user if self.request.user.is_authenticated else None,
            )
        messages.success(self.request, 'Registro salvo com sucesso.')
        return redirect(
            'painel:edit',
            self.resource.app_label,
            self.resource.model_name,
            obj.pk,
        )


class ResourceDeleteView(ResourceMixin, DeleteView):
    template_name = 'painel/confirm_delete.html'

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)
        # After auth mixins run, resource is set; block forbidden deletes early on GET/POST
        return response

    def get(self, request, *args, **kwargs):
        if not self.resource.allow_delete or not self.user_can('delete') or self.model is SiteSettings:
            messages.error(request, 'Exclusão não permitida para este recurso.')
            return redirect('painel:list', self.resource.app_label, self.resource.model_name)
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        if not self.resource.allow_delete or not self.user_can('delete') or self.model is SiteSettings:
            messages.error(request, 'Exclusão não permitida para este recurso.')
            return redirect('painel:list', self.resource.app_label, self.resource.model_name)
        return super().post(request, *args, **kwargs)

    def get_object(self, queryset=None):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs['pk'])

    def get_success_url(self):
        return reverse(
            'painel:list',
            args=[self.resource.app_label, self.resource.model_name],
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(self.resource_context(object=self.object))
        return ctx

    def form_valid(self, form):
        messages.success(self.request, 'Registro excluído.')
        return super().form_valid(form)


class SiteSettingsShortcutView(StaffRequiredMixin, View):
    """Abre direto o singleton de configurações."""

    def get(self, request):
        obj = SiteSettings.load()
        return redirect('painel:edit', 'cms', 'sitesettings', obj.pk)
