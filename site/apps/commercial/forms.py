from django import forms
from django.core.exceptions import ValidationError

from apps.catalog.models import Kit

from .models import InterestRequest

UF_CHOICES = [
    ('', 'Selecione'),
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
        label='Não preencher',
    )
    privacy_accepted = forms.BooleanField(
        required=True,
        label='Li e estou ciente do aviso de privacidade',
    )
    state = forms.ChoiceField(choices=UF_CHOICES, label='Estado')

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
            'responsible_name': 'Nome do responsável',
            'institution': 'Instituição',
            'role': 'Cargo',
            'institution_type': 'Tipo de instituição',
            'city': 'Município',
            'email': 'E-mail',
            'phone': 'Telefone / WhatsApp',
            'kit_interest': 'Kit de interesse',
            'estimated_classes': 'Turmas estimadas',
            'objective': 'Objetivo do contato',
            'message': 'Mensagem',
        }
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Contexto da rede, turma ou prazo (opcional detalhar)'}),
            'estimated_classes': forms.NumberInput(attrs={'min': 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['kit_interest'].queryset = Kit.objects.filter(
            status=Kit.Status.PUBLISHED,
        ).select_related('product_line')
        self.fields['kit_interest'].required = False
        self.fields['kit_interest'].empty_label = 'Ainda não sei / vários kits'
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
            raise ValidationError('Envio bloqueado.')
        return value

    def clean_privacy_accepted(self):
        if not self.cleaned_data.get('privacy_accepted'):
            raise ValidationError('É necessário aceitar o aviso de privacidade.')
        return True

    def clean_state(self):
        state = (self.cleaned_data.get('state') or '').upper()
        if len(state) != 2:
            raise ValidationError('Informe a UF com 2 letras.')
        return state
