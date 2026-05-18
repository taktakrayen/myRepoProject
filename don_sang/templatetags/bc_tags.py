from django import template
register = template.Library()

@register.filter
def has_donneur(user):
    return hasattr(user, 'donneur')

@register.filter
def has_hopital(user):
    return hasattr(user, 'hopital')
