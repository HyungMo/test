"""wagtailfontawesome 패키지(1.2.1)는 Wagtail 5.0에서 제거된 wagtail.core.hooks 를 불러 와서 Wagtail 8에서는
앱으로 켤 수 없다. 패키지는 아이콘 CSS와 글꼴 파일을 공급하는 용도로만 쓰고(settings 의 STATICFILES_DIRS),
같은 이름의 템플릿 태그는 여기서 같은 HTML을 내보낸다. (templates/includes/head.html 이 이 태그를 쓴다)
"""
from django import template
from django.conf import settings
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """Font Awesome CSS 링크."""
    return format_html(
        '<link rel="stylesheet" href="{}wagtailfontawesome/css/fontawesome.css">',
        settings.STATIC_URL,
    )
