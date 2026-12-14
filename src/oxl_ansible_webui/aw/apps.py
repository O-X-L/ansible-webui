from django.apps import AppConfig
from django.dispatch import receiver
from django.db.backends.signals import connection_created
from django.shortcuts import redirect


class AwConfig(AppConfig):
    name = 'aw'
    verbose_name = 'Ansible-WebUI'


# configuring sqlite at application startup/connection initialization
@receiver(connection_created)
def configure_sqlite(connection, **kwargs):
    if connection.vendor == 'sqlite':
        with connection.cursor() as cursor:
            # https://www.sqlite.org/pragma.html#pragma_journal_mode
            cursor.execute('PRAGMA journal_mode = WAL;')
            # https://www.sqlite.org/pragma.html#pragma_busy_timeout
            cursor.execute('PRAGMA busy_timeout = 5000;')
            # https://www.sqlite.org/pragma.html#pragma_synchronous
            cursor.execute('PRAGMA synchronous = NORMAL;')


class UrlBasePrefixMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # handle serving the app under a base-prefix (see: FORCE_SCRIPT_NAME)
        # pylint: disable=C0415
        from django.conf import settings

        prefix = settings.FORCE_SCRIPT_NAME
        if prefix:
            path = request.path_info

            if path in (prefix, f'{prefix}/'):
                return redirect(settings.LOGIN_REDIRECT_URL, permanent=True)

            if path.startswith(f'{prefix}/'):
                # strip the prefix so URL-resolution works as expected
                request.path_info = path[len(prefix):]
                request.path = path

            else:
                # request was made without the prefix - redirect to it
                target = f'{prefix}{path}'
                if request.META.get('QUERY_STRING'):
                    target = f'{target}?{request.META["QUERY_STRING"]}'

                return redirect(target, permanent=True)

        return self.get_response(request)


class AwMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.path_info.startswith('/api/') and 'Cache-Control' not in response:
            response['Cache-Control'] = 'no-cache, max-age=0'

        return response
