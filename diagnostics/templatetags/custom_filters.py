# diagnostics/templatetags/custom_filters.py
import re
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter(name='to_list')
def to_list(value):
    """
    Convierte un string numerado (ej. "1. Titulo: Texto.") en una
    lista ordenada HTML (<ol><li><strong>Titulo:</strong> Texto.</li></ol>).
    """
    if not isinstance(value, str):
        return value

    # Divide el string en items basados en el patrón "número. "
    items = re.split(r'\s*\d+\.\s*', value)

    if items and not items[0]:
        items.pop(0)

    if not items:
        return value

    html_list = '<ol>'

    for i, item in enumerate(items, 1):
        clean_item = item.strip()
        if not clean_item:
            continue

        # Buscamos la primera palabra seguida de dos puntos (ej. "Monitoreo:")
        match = re.match(r'^(.*?):', clean_item)

        if match:
            # Si encontramos un título...
            title = match.group(1) + ":"  # Capturamos el título y añadimos los dos puntos
            text = clean_item[len(title):].strip()
            list_item = f'<li><strong>{i}. {title}</strong> {text}</li>'
        else:
            # Si no hay título, solo mostramos el item numerado
            list_item = f'<li><strong>{i}.</strong> {clean_item}</li>'

        html_list += list_item

    html_list += '</ol>'

    return mark_safe(html_list)