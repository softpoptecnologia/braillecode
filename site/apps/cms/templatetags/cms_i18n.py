from django import template
from django.utils.translation import get_language

register = template.Library()


@register.filter(name='t')
def cms_translate(obj, field_name: str):
    """Uso: {{ section|t:'title' }} — lê i18n do CMS no idioma atual."""
    if obj is None:
        return ''
    if hasattr(obj, 't'):
        return obj.t(field_name)
    return getattr(obj, field_name, '') or ''


@register.simple_tag
def current_lang():
    return (get_language() or 'pt-br').lower()
