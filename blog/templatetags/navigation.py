from django import template

register = template.Library()


@register.simple_tag
def get_menu_items():
    """List of menu items for the navigation bar."""
    return [
        {"title": "Лента записей", "url_name": "blog:index"},
        {"title": "О проекте", "url_name": "pages:about"},
        {"title": "Наши правила", "url_name": "pages:rules"},
    ]
