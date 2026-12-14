from django.db import close_old_connections

from aw.config.environment import get_aw_env_var_or_default


# handle errors like "MySQLdb.OperationalError: (2006, 'Server has gone away')" and
# psycopg connection-loss when using long-lived connections (e.g. in job-threads)
def close_old_db_connections():
    if get_aw_env_var_or_default('db_type') not in ['mysql', 'psql']:
        return

    close_old_connections()
