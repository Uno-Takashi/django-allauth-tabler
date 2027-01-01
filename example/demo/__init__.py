from importlib.metadata import version

# The release of allauth, such as (65, 23)
VERSION = tuple(int(part) for part in version("django-allauth").split(".")[:2])
