from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from apps.catalog.models import Kit

from .models import InterestRequest

UF_CHOICES = [
    ('', _('Selecione')),
    ('AC', 'AC'), ('AL', 'AL'), ('AP', 'AP'), ('AM', 'AM'), ('BA', 'BA'),
    ('CE', 'CE'), ('DF', 'DF'), ('ES', 'ES'), ('GO', 'GO'), ('MA', 'MA'),
    ('MT', 'MT'), ('MS', 'MS'), ('MG', 'MG'), ('PA', 'PA'), ('PB', 'PB'),
    ('PR', 'PR'), ('PE', 'PE'), ('PI', 'PI'), ('RJ', 'RJ'), ('RN', 'RN'),
    ('RS', 'RS'), ('RO', 'RO'), ('RR', 'RR'), ('SC', 'SC'), ('SP', 'SP'),
    ('SE', 'SE'), ('TO', 'TO'),
]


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
    state = forms.ChoiceField(choices=UF_CHOICES, label=_('Estado'))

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
            'city': _('Município'),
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
            'email': forms.EmailInput(attrs={
                'autocomplete': 'email',
                'inputmode': 'email',
            }),
            'phone': forms.TextInput(attrs={
                'autocomplete': 'tel',
                'inputmode': 'tel',
                'data-mask': 'phone-br',
                'placeholder': '(00) 00000-0000',
                'maxlength': '16',
            }),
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
        for name, field in self.fields.items():
            if name == 'website':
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
        state = (self.cleaned_data.get('state') or '').upper()
        if len(state) != 2:
            raise ValidationError(_('Informe a UF com 2 letras.'))
        return state

    def clean_phone(self):
        phone = self.cleaned_data.get('phone') or ''
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if not digits:
            return ''
        if len(digits) < 10 or len(digits) > 13:
            raise ValidationError(
                _('Informe um telefone válido com DDD (10 ou 11 dígitos).'),
            )
        if len(digits) == 11:
            return f'({digits[:2]}) {digits[2:7]}-{digits[7:]}'
        if len(digits) == 10:
            return f'({digits[:2]}) {digits[2:6]}-{digits[6:]}'
        # Com DDI 55…
        if digits.startswith('55') and len(digits) in {12, 13}:
            local = digits[2:]
            if len(local) == 11:
                return f'+55 ({local[:2]}) {local[2:7]}-{local[7:]}'
            return f'+55 ({local[:2]}) {local[2:6]}-{local[6:]}'
        return phone
