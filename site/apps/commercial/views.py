from urllib.parse import quote

from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods

from apps.cms.models import PageContent, SiteSettings

from .forms import InterestRequestForm
from .models import InterestRequest


def published(qs):
    return qs.filter(status='published')


@require_http_methods(['GET', 'POST'])
def contact_page(request):
    page = published(PageContent.objects.filter(slug='contato')).first()
    settings_obj = SiteSettings.load()

    if request.method == 'POST':
        form = InterestRequestForm(request.POST)
        if form.is_valid():
            if form.cleaned_data.get('website'):
                messages.error(request, _('Não foi possível enviar a solicitação.'))
                return redirect('commercial:contact')
            obj: InterestRequest = form.save(commit=False)
            obj.honeypot = form.cleaned_data.get('website', '')
            obj.ip_address = _client_ip(request)
            obj.user_agent = (request.META.get('HTTP_USER_AGENT') or '')[:255]
            obj.save()
            request.session['last_interest_protocol'] = obj.protocol
            messages.success(
                request,
                _('Solicitação registrada. Protocolo %(protocol)s.') % {
                    'protocol': obj.protocol,
                },
            )
            return redirect('commercial:contact_success', protocol=obj.protocol)
    else:
        initial = {}
        kit = request.GET.get('kit')
        if kit:
            initial['kit_interest'] = kit
        objective = request.GET.get('objective')
        if objective:
            initial['objective'] = objective
        form = InterestRequestForm(initial=initial)

    return render(
        request,
        'pages/contact.html',
        {
            'page': page,
            'form': form,
            'privacy_summary': settings_obj.privacy_summary,
        },
    )


def contact_success(request, protocol):
    interest = InterestRequest.objects.filter(protocol=protocol).first()
    if not interest:
        messages.warning(request, _('Protocolo não encontrado.'))
        return redirect('commercial:contact')
    if request.session.get('last_interest_protocol') != protocol:
        # Evita reexibir dados sensíveis por URL adivinhável sem sessão recente.
        messages.info(request, _('Consulte sua equipe com o protocolo informado.'))
        return redirect('commercial:contact')

    settings_obj = SiteSettings.load()
    whatsapp_url = ''
    if settings_obj.whatsapp_number:
        msg = _(
            'Olá! Acabei de registrar a manifestação de interesse '
            '%(protocol)s no site da BrailleCode e gostaria de conversar.'
        ) % {'protocol': interest.protocol}
        whatsapp_url = (
            f'https://wa.me/{settings_obj.whatsapp_number}?text={quote(msg)}'
        )

    return render(
        request,
        'pages/contact_success.html',
        {
            'interest': interest,
            'whatsapp_url': whatsapp_url,
        },
    )


def _client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')
