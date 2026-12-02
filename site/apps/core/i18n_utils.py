"""Helpers de idioma — CMS em PT só no português."""

from django.utils.translation import get_language


def use_cms_copy() -> bool:
    lang = (get_language() or 'pt-br').lower()
    return lang in {'pt-br', 'pt'}
