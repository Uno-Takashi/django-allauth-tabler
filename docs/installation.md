# Installation

| | Versions |
|---|---|
| Python | 3.10 to 3.15, PyPy 3.11 |
| Django | 5.2, 6.0, 6.1 |
| django-allauth | 65.8.1 or later, tested with 65.8, 65.11, 65.14, 65.17, 65.20 and the newest |

1. `pip install django-allauth-tabler`
2. Put `"allauth_tabler"` before `"allauth"` in `INSTALLED_APPS`. Django takes a template from the first app that has it.
3. For production, run `manage.py collectstatic` as usual.

`manage.py check` reports a wrong order (`allauth_tabler.E001`) and mistakes in the [options](options.md).

The static files need `django.contrib.staticfiles`, and the messages of allauth need `django.contrib.messages` with its
context processor. Both are in every new Django project.

## Own templates

Templates of your project win over the theme, as they win over allauth. To change something on every page, extend a
layout in a file with a path of your own and use the blocks of allauth:

```django
{# templates/account/base_entrance.html #}
{% extends "allauth/layouts/entrance.html" %}
{% block body %}
    {{ block.super }}
    <footer>Bookshop Ltd</footer>
{% endblock %}
```

In your own pages for accounts, use the elements of allauth. They get the look of the theme:

```django
{% extends "allauth/layouts/manage.html" %}
{% load allauth %}
{% block content %}
    {% element h1 %}Newsletter{% endelement %}
    {% element form method="post" %}
        {% slot body %}
            {% csrf_token %}
            {% element fields form=form %}{% endelement %}
        {% endslot %}
        {% slot actions %}
            {% element button type="submit" %}Save{% endelement %}
        {% endslot %}
    {% endelement %}
{% endblock %}
```

allauth documents its [elements and layouts](https://docs.allauth.org/en/latest/common/templates.html).

## Content Security Policy

The theme has no scripts, inline styles or files from other servers. `style-src 'self'; img-src 'self' data:` is
enough for it. allauth itself needs `script-src 'self'` for passkeys and for a question before an address is removed.
