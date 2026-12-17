import re

from django import forms
from django.core.exceptions import ValidationError

from site_content.templatetags.site_tags import rupiah

PRICE_PATTERN = re.compile(r"^(?:\d+|\d{1,3}(?:\.\d{3})+|\d{1,3}(?:,\d{3})+)$")
PRICE_ERROR = "Type the full price, e.g. 150.000"


def parse_rupiah(text):
    text = (text or "").strip()
    text = re.sub(r"^rp\.?\s*", "", text, flags=re.IGNORECASE)
    if not text:
        return None
    if not PRICE_PATTERN.match(text):
        raise ValidationError(PRICE_ERROR, code="invalid")
    return int(text.replace(".", "").replace(",", ""))


def show_rupiah(value):
    return rupiah(value, "id")


class RupiahField(forms.IntegerField):
    widget = forms.TextInput

    def __init__(self, **kwargs):
        kwargs.pop("step_size", None)
        super().__init__(**kwargs)
        self.widget.attrs.update({"inputmode": "decimal", "placeholder": "e.g. 150.000", "autocomplete": "off"})

    def to_python(self, value):
        if value in self.empty_values:
            return None
        if isinstance(value, int):
            return value
        return parse_rupiah(str(value))

    def prepare_value(self, value):
        if isinstance(value, int):
            return show_rupiah(value)[2:]
        return value
