from django import template

register = template.Library()


@register.filter
def get_by_key(value, arg):
    """Retrieve value from a dictionary using a variable key."""
    return value.get(arg, '')  # Default to empty string if key not found
