from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Kit

from .models import InterestRequest


class InterestRequestForm(forms.ModelForm):
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'hp-field',
            'tabindex': '-1',
            'autocomplete': 'off',
            'aria-hidden': 'true',
        }),
        label=_('Não preencher'),
    )
    privacy_accepted = forms.BooleanField(
        required=True,
        label=_('Li e estou ciente do aviso de privacidade'),
    )

    class Meta:
        model = InterestRequest
        fields = [
            'responsible_name',
            'institution',
            'role',
            'institution_type',
            'city',
            'state',
            'email',
            'phone',
            'kit_interest',
            'estimated_classes',
            'objective',
            'message',
            'privacy_accepted',
        ]
        labels = {
            'responsible_name': _('Nome do responsável'),
            'institution': _('Instituição'),
            'role': _('Cargo'),
            'institution_type': _('Tipo de instituição'),
            'city': _('Cidade'),
            'state': _('Estado / região'),
            'email': _('E-mail'),
            'phone': _('Telefone / WhatsApp'),
            'kit_interest': _('Kit de interesse'),
            'estimated_classes': _('Turmas estimadas'),
            'objective': _('Objetivo do contato'),
            'message': _('Mensagem'),
        }
        widgets = {
            'responsible_name': forms.TextInput(attrs={
                'autocomplete': 'name',
            }),
            'institution': forms.TextInput(attrs={
                'autocomplete': 'organization',
            }),
            'role': forms.TextInput(attrs={
                'autocomplete': 'organization-title',
            }),
            'city': forms.TextInput(attrs={
                'autocomplete': 'address-level2',
            }),
            'state': forms.TextInput(attrs={
                'autocomplete': 'address-level1',
                'placeholder': _('Ex.: PE, California, Île-de-France'),
            }),
            'email': forms.EmailInput(attrs={
                'autocomplete': 'email',
                'inputmode': 'email',
            }),
            'phone': forms.HiddenInput(),
            'estimated_classes': forms.NumberInput(attrs={
                'min': 1,
                'inputmode': 'numeric',
                'data-mask': 'digits',
            }),
            'message': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': _('Contexto da rede, turma ou prazo'),
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['kit_interest'].queryset = Kit.objects.filter(
            status=Kit.Status.PUBLISHED,
        ).select_related('product_line')
        self.fields['kit_interest'].required = False
        self.fields['kit_interest'].empty_label = _('Ainda não sei / vários kits')
        self.fields['phone'].required = False
        for name, field in self.fields.items():
            if name in {'website', 'phone'}:
                continue
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f'{css} field-input'.strip()
            if field.required:
                field.widget.attrs['aria-required'] = 'true'

    def clean_website(self):
        value = self.cleaned_data.get('website', '')
        if value:
            raise ValidationError(_('Envio bloqueado.'))
        return value

    def clean_privacy_accepted(self):
        if not self.cleaned_data.get('privacy_accepted'):
            raise ValidationError(_('É necessário aceitar o aviso de privacidade.'))
        return True

    def clean_state(self):
        state = (self.cleaned_data.get('state') or '').strip()
        if len(state) < 2:
            raise ValidationError(_('Informe o estado ou a região.'))
        return state[:80]

    def clean_phone(self):
        phone = self.cleaned_data.get('phone') or ''
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if not digits:
            return ''
        # E.164: 8–15 dígitos no total (DDI + nacional)
        if len(digits) < 8 or len(digits) > 15:
            raise ValidationError(
                _('Informe um telefone internacional válido com DDI.'),
            )
        return f'+{digits}'
