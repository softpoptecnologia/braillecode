from django.db import models
from django.utils.translation import get_language


class TranslatableMixin(models.Model):
    """
    Campos em português ficam nas colunas normais.
    Traduções em `i18n`: {"en": {"title": "...", "subtitle": "..."}, ...}
    """

    i18n = models.JSONField(
        'traduções',
        default=dict,
        blank=True,
        help_text=(
            'JSON por idioma (en, es, fr, ru, zh-hans, yrl). '
            'Ex.: {"en": {"title": "Hello", "subtitle": "..."}}'
        ),
    )

    class Meta:
        abstract = True

    def t(self, field: str, lang: str | None = None, default: str = '') -> str:
        base = getattr(self, field, None)
        if base is None:
            base = default
        lang = (lang or get_language() or 'pt-br').lower()
        if lang in {'pt-br', 'pt'}:
            return base or default
        data = self.i18n or {}
        for code in (lang, lang.split('-')[0], 'en'):
            block = data.get(code) or {}
            value = block.get(field)
            if value:
                return value
        return base or default
