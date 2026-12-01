from django import forms
from django.forms import modelform_factory

WIDGET_CLASS = 'form-control'

# Rótulos em português para o painel (cobre campos sem verbose_name no model).
FIELD_LABELS_PT = {
    'accent_color': 'Cor de destaque',
    'accessibility_features': 'Recursos de acessibilidade',
    'accessibility_notes': 'Notas de acessibilidade',
    'accessibility_tags': 'Tags de acessibilidade',
    'activity': 'Atividade',
    'alt_text': 'Texto alternativo',
    'answer': 'Resposta',
    'assessment': 'Avaliação',
    'assessment_note': 'Nota de avaliação',
    'audience': 'Público-alvo',
    'axis': 'Eixo curricular',
    'bio': 'Biografia',
    'body': 'Texto / conteúdo',
    'button_label': 'Texto do botão',
    'button_url': 'Link do botão',
    'caption': 'Legenda',
    'captions_text': 'Legendas',
    'category': 'Categoria',
    'challenges': 'Desafios',
    'city': 'Município',
    'code': 'Código',
    'commercial_status': 'Status comercial',
    'contact_email': 'E-mail de contato',
    'cover_art_label': 'Rótulo da capa',
    'cover_image': 'Imagem de capa',
    'cover_slot': 'Slot da capa',
    'cta_label': 'Texto da chamada (CTA)',
    'cta_url': 'Link da chamada (CTA)',
    'curriculum_axes': 'Eixos curriculares',
    'description': 'Descrição',
    'duration_minutes': 'Duração (minutos)',
    'duration_seconds': 'Duração (segundos)',
    'education_stage': 'Etapa de ensino',
    'email': 'E-mail',
    'estimated_classes': 'Quantidade estimada de turmas',
    'event_date': 'Data do evento',
    'external_url': 'URL externa',
    'eyebrow': 'Chapéu / etiqueta',
    'file': 'Arquivo',
    'focus': 'Foco',
    'focus_note': 'Nota de foco',
    'footer_text': 'Texto do rodapé',
    'future_note': 'Nota de etapa futura',
    'highlight_existing': 'Maior destaque visual (produto existente)',
    'icon_labels': 'Rótulos de ícone',
    'image': 'Imagem',
    'institution': 'Instituição',
    'institution_type': 'Tipo de instituição',
    'interest_cta_label': 'Texto do CTA de interesse',
    'internal_notes': 'Observações internas',
    'is_available_now': 'Capacidade existente agora',
    'is_featured': 'Destaque',
    'is_media_ready': 'Mídia pronta para reprodução',
    'is_placeholder': 'É placeholder',
    'is_planned': 'Evento planejado',
    'is_proposed_association': 'Associação proposta (ainda não confirmada)',
    'is_ready': 'Conteúdo disponível',
    'is_research_line': 'Linha de pesquisa futura',
    'is_verified': 'Verificado',
    'key': 'Chave da seção',
    'kind': 'Tipo',
    'kit': 'Kit',
    'kit_interest': 'Kit de interesse',
    'knowledge_object': 'Objeto de conhecimento',
    'lead': 'Lead / introdução',
    'learning_phase': 'Fase de aprendizagem',
    'learning_phases': 'Fases de aprendizagem',
    'level': 'Nível',
    'local_file': 'Arquivo local',
    'location': 'Local',
    'materials': 'Materiais',
    'media_slot_label': 'Rótulo do slot de mídia',
    'media_type': 'Tipo de mídia',
    'message': 'Mensagem',
    'modality': 'Modalidade',
    'name': 'Nome',
    'objective': 'Objetivo',
    'objectives': 'Objetivos',
    'official_source': 'Fonte oficial',
    'page_slug': 'Slug da página (onde aparece)',
    'pedagogical_notes': 'Orientações pedagógicas',
    'phone': 'Telefone / WhatsApp',
    'photo': 'Foto',
    'photo_ready': 'Foto pronta',
    'primary_cta_label': 'Texto do botão principal',
    'primary_cta_url': 'Link do botão principal',
    'privacy_accepted': 'Privacidade aceita',
    'privacy_summary': 'Resumo de privacidade',
    'product_line': 'Linha de produto',
    'protocol': 'Protocolo',
    'published_at': 'Publicado em',
    'question': 'Pergunta',
    'responsible_name': 'Nome do responsável',
    'role': 'Cargo / função',
    'school_stage': 'Etapa escolar',
    'school_year': 'Ano / série',
    'script_notes': 'Roteiro proposto',
    'secondary_cta_label': 'Texto do botão secundário',
    'secondary_cta_url': 'Link do botão secundário',
    'seo_description': 'Descrição SEO',
    'seo_title': 'Título SEO',
    'short_description': 'Descrição curta',
    'show_accessibility_toolbar': 'Exibir barra de acessibilidade',
    'site_name': 'Nome do site',
    'skill': 'Habilidade',
    'skills': 'Habilidades',
    'slot_key': 'Chave do slot',
    'slug': 'Slug (URL)',
    'sort_order': 'Ordem de exibição',
    'source_url': 'URL de origem',
    'stage': 'Etapa',
    'state': 'Estado (UF)',
    'status': 'Status',
    'steps': 'Passo a passo',
    'subtitle': 'Subtítulo',
    'summary': 'Resumo',
    'support_sentence': 'Frase de apoio',
    'tagline': 'Slogan',
    'template_hint': 'Dica de template',
    'title': 'Título',
    'tone': 'Tom visual',
    'topic': 'Tópico',
    'trails': 'Trilhas',
    'transcript': 'Transcrição',
    'usage_modality': 'Modalidade de uso',
    'verification_note': 'Nota de verificação',
    'verification_status': 'Status de verificação',
    'video': 'Vídeo',
    'video_script': 'Roteiro do vídeo',
    'whatsapp_default_message': 'Mensagem padrão do WhatsApp',
    'whatsapp_number': 'WhatsApp (somente dígitos com DDI)',
    'year': 'Ano',
    'created_at': 'Criado em',
    'updated_at': 'Atualizado em',
}


def build_model_form(model, exclude=(), extra_widgets=None):
    widgets = {}
    for f in model._meta.fields:
        if f.name in exclude:
            continue
        name = f.get_internal_type()
        if name in {'TextField'}:
            widgets[f.name] = forms.Textarea(attrs={'class': WIDGET_CLASS, 'rows': 4})
        elif name in {'BooleanField', 'NullBooleanField'}:
            widgets[f.name] = forms.CheckboxInput(attrs={'class': 'form-check-input'})
        elif name in {'DateField', 'DateTimeField'}:
            widgets[f.name] = forms.DateTimeInput(
                attrs={'class': WIDGET_CLASS, 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ) if name == 'DateTimeField' else forms.DateInput(
                attrs={'class': WIDGET_CLASS, 'type': 'date'},
            )
        elif name in {'FileField', 'ImageField'}:
            widgets[f.name] = forms.ClearableFileInput(attrs={'class': 'form-control-file'})
        else:
            widgets[f.name] = forms.TextInput(attrs={'class': WIDGET_CLASS})
            if getattr(f, 'choices', None) and f.choices:
                widgets[f.name] = forms.Select(attrs={'class': 'form-control'})
            if f.is_relation and f.many_to_one:
                widgets[f.name] = forms.Select(attrs={'class': 'form-control'})

    if extra_widgets:
        widgets.update(extra_widgets)

    Form = modelform_factory(model, exclude=list(exclude) or None, widgets=widgets)

    for f in model._meta.many_to_many:
        if f.name in exclude:
            continue
        if f.name not in Form.base_fields:
            continue
        Form.base_fields[f.name].widget = forms.SelectMultiple(
            attrs={'class': 'form-control', 'size': 6}
        )

    for name, field in Form.base_fields.items():
        if name in FIELD_LABELS_PT:
            field.label = FIELD_LABELS_PT[name]
        elif field.label:
            # Se o verbose_name do model já for PT, mantém; senão humaniza em PT genérico
            label = str(field.label)
            if label == name.replace('_', ' ').title() or label == name:
                field.label = FIELD_LABELS_PT.get(name, label)

    return Form
