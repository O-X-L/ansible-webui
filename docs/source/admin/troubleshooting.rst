.. _administration_troubleshooting:

.. include:: ../_include/head.rst

.. |ts_sys_ov| image:: ../_static/img/troubleshoot_system_overview.svg
   :class: wiki-img

.. |env_dark| image:: ../_static/img/env_dark.webp
   :class: wiki-img-sm-dark

.. |env_light| image:: ../_static/img/env_light.webp
   :class: wiki-img-sm-light

===============
Troubleshooting
===============

Topology
########

This Ansible-WebUI is made of a few main components.

It will be beneficial for the troubleshooting process if we find out in which the error occurs.

|ts_sys_ov|

----

Verbosity
#########

You can enable the debug mode at the :code:`System - Settings` page.

If that is not possible you can alternatively set the :code:`AW_DEBUG` environmental variable.

This debug mode **SHOULD ONLY BE ENABLED TEMPORARILY**! It could possibly open attack vectors.

You might need to restart the application to apply this setting.

----

Versions
#########

You can find the versions of software packages in use at the :code:`System - Environment` page.

It covers:

* General system-information (AW stack, OS, Service-User context)

* Ansible configuration discovered by the Ansible-Runner (*outside of a repository*)

* Ansible collections discovered and their versions

* Python modules in use and their versions

|env_light|

|env_dark|

Alternatively you can check it from the cli: :code:`oxl-ansible-webui-cli --version`

----

Job Execution
*************

If you want to troubleshoot a job execution, you will have to find out if it is an issue with Ansible or the WebUI system.

The Ansible execution itself can fail because of some common issues:

* Unable to connect

  * Network issue
  * Wrong credentials supplied
  * Target system is mis-configured

* Controller dependencies

  * Ansible needs Python Modules and in some cases Ansible Collections and Ansible Roles to function correctly

    These need to be installed and should be up-to-date.

    You can find the current versions used by your Controller system at the :code:`System - Environment` page

  * If you are using Docker - you can install those dependencies using requirements-files. See :ref:`Administration - Docker <administration_docker>`

* to be continued..

----

Common Issues
*************

SSH Hostkey Verification
========================

**Error**: While executing Ansible you see: :code:`Host key verification failed`

**Problem**:

* SSH has a security feature that should keep you safe from `man-in-the-middle attacks <https://en.wikipedia.org/wiki/Man-in-the-middle_attack>`_ which could allow the attacker to take over your SSH account/credentials.

  See also: `Ansible Docs - Hostkey Verification <https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html>`_

* As this security feature is important you **SHOULD NOT DISABLE IT IN PRODUCTION** by adding the environmental variable `ANSIBLE_HOST_KEY_CHECKING=False` to your jobs!

* In production you might want to either:

  * Utilize the :ref:`System SSH-Hostkeys <usage_ssh_hostkeys>`

  * Maintain a `list of known-good hostkeys <https://en.wikibooks.org/wiki/OpenSSH/Client_Configuration_Files#~/.ssh/known_hosts>`_

    You can specify which :code:`known_hosts` file AW should use, using the config setting :code:`AW_SSH_KNOWN_HOSTS`

  * Implement `CA signed-hostkeys <https://access.redhat.com/documentation/en-us/red_hat_enterprise_linux/6/html/deployment_guide/sec-creating_ssh_ca_certificate_signing-keys>`_


----

Python Module not installed
===========================

**Error**: While executing Ansible you see: :code:`No module named '<MODULE>'`

**Problem**:

* Your Ansible controller system is missing a required Python3 module!

* If you are NOT using Docker, you can install it manually using PIP: :code:`python3 -m pip install <MODULE>`

  You could also find and install the module using your systems package manager: :code:`sudo apt install python3-<MODULE>` (NOTE: these packages are older versions)

* If you are using Docker, you can create and mount a :code:`requirements.txt` and restart your container. See also: :ref:`Administration - Docker <administration_docker>`

----

CSRF Failed
===========

**Error**: After submitting a form you see: :code:`Forbidden (403) CSRF verification failed. Request aborted.`

**Problem**:

* The hostname you are using to access AW is probably not configured as/listed in :code:`AW_HOSTNAMES`

----

SSH Shared connection
=====================

**Error**: While executing Ansible you see: :code:`Shared connection to <IP> closed`

**Problem**:

* This seems to be an issue of how Ansible calls SSH. Have seen it happen on a few systems - even with using vanilla Ansible via CLI.

  The issue is that a :code:`mux` process has not terminated gracefully.

  Search for the process: :code:`ps -aux | grep mux` and kill it `kill -9 <PID>` (*the PID is the number in the second column*)

----

.. _administration_troubleshooting_saml:

SAML Issues
===========

To get more information - you can enable its logging by adding this block to the config file:

.. code-block:: yaml

    ...

    SAML:
        LOGGING:
            version: 1
            formatters:
                simple:
                  format: '[%(asctime)s] [%(levelname)s] [%(name)s.%(funcName)s] %(message)s'
            handlers:
                stdout:
                    class: 'logging.StreamHandler'
                    stream: 'ext://sys.stdout'
                    level: 'DEBUG'
                    formatter: 'simple'
            loggers:
                saml2:
                    level: 'DEBUG'
            root:
                level: 'DEBUG'
                handlers: ['stdout']


Note: The SAML config-file is only reloaded on restart.

**Common errors you might encounter**:

* :code:`CSRF validation failed` - the ACS url may not be configured correctly

* If you see a page with an error-code - you can look-up `their references here <https://github.com/mostafa/django-saml2-auth/blob/main/django_saml2_auth/errors.py>`_

  Per example:

  * :code:`1107` means you supplied an invalid SAML configuration or the :code:`xmlsec` package is not installed

  * :code:`1110` means you might need to check your IDPs metadata and modify the :code:`NAME_ID_FORMAT` setting

  * :code:`1113` and :code:`1114` mean you have not or mis-configured your attribute mappings

  * :code:`1131 (INVALID_NEXT_URL)` means you have to add your Application-Domain as :code:`ALLOWED_REDIRECT_HOSTS: ["<YOUR-DOMAIN>"]`

Note: SAML testing has been done using the `mocksaml.com <https://mocksaml.com/>`_ service


----

.. _administration_troubleshooting_ldap:

LDAP Issues
===========

To get more information - you can enable its logging by adding this block to the config file:

.. code-block:: yaml

    ...

    LDAP:
        ...

        LOGGING:  # DO NOT PERMANENTLY ENABLE! overrides application-logging
            version: 1
            formatters:
                simple:
                    format: '[%(asctime)s] [%(levelname)s] [%(name)s.%(funcName)s] %(message)s'
            handlers:
                stdout:
                    class: 'logging.StreamHandler'
                    stream: 'ext://sys.stdout'
                    level: 'DEBUG'
                    formatter: 'simple'
            loggers:
                django_auth_ldap:
                    level: 'DEBUG'
            root:
                level: 'WARNING'
                handlers: ['stdout']

Note: The LDAP config-file is only reloaded on restart.

**Common errors you might encounter**:

* :code:`LDAP bind failed: ... invalidCredentials (49)` - wrong bind-user/password or the user-DN was not found.
  Note that many LDAP-servers (e.g: Samba-AD) reject plain simple-binds:
  use :code:`ldaps://` or :code:`START_TLS: true`

* :code:`(91) Server Down` / connection-refused - check :code:`SERVER_URI` host/port and firewall.
  For Docker: make sure the LDAP-server is resolvable/reachable from within the container

* Certificate validation errors - your LDAP-server may use an internal CA.
  Provide it with :code:`CA_CERT_FILE` or use a publicly trusted certificate

* Logins fail while :code:`ldapsearch` works - the default :code:`USER_FILTER` is :code:`(uid=%(user)s)`.
  For Active-Directory use: :code:`(sAMAccountName=%(user)s)`.
  Also make sure the user-attributes exist as expected (:code:`USER_ATTR_MAP`)


Edge-Case Issues
****************

Connection in use
=================

**Error**: While starting AW you see: :code:`Connection in use: ('127.0.0.1', 8000)`

**Problem**

* Make sure no other process is binding to port 8000: :code:`netstat -tulpn | grep 8000`

  If that is the case - you can set the :code:`AW_PORT` env-var to change the port to be used.

* The app failed last time. There is still an old process running. If this happens repeatedly - open an issue!

  You can find and kill it:

  .. code-block:: bash

      # find it
      pgrep -f oxl-ansible-webui
      netstat -tulpn | grep 8000
      ps -aux | grep oxl-ansible-webui | grep -v grep

      # kill it
      pkill -f oxl_ansible_webui
      kill -9 <PID>

----

Database is locked
==================

**Error**: The Web interface shows a plain :code:`Error 500` and the console shows :code:`django.db.utils.OperationalError: database is locked`

**Problem**:

* I've encountered this issue a few times. It occurs because the `SQLite database is locked by a write-operation <https://github.com/ansibleguy/webui/issues/6>`_.

  Restarting the application is the easiest way of working around it.

  If it occurs more often - please open an issue!

* If you are running many jobs - you could try to keep a minute between their scheduled executions.

----

Too Many Log Files exist
========================

**Error**: Job logs are currently not cleaned automatically. You may want to clean them manually periodically.

**Resolution**:

* You can easily remove all log-files older than N days with this command:

.. code-block:: bash

    MAX_LOG_AGE=7  # days
    cd ~/.local/share/ansible-webui/
    find . -type f -mtime +${MAX_LOG_AGE} -name "*.log" -delete

----

Database Migration Issues
=========================

*Note: This is a general guide on how to handle Django migration issues. It could also be helpful if you are running another Django app.*

**Error**: After a version upgrade you see :code:`django.db.utils.OperationalError: no such column` or even :code:`django.db.utils.OperationalError: no such table`

**Problem**:

* It seems the database schema was not upgraded. This is normally done automatically at application startup.

* You can try to execute the migrations manually:

  * Stop the application

  * Enter the application context & try to upgrade

    .. code-block:: bash

        # when running as local service-user
        su <SERVICE-USER> --login --shell /bin/bash

        # when running in docker
        docker exec -it ansible-webui /bin/sh

        # set the path to your database
        export AW_DB=<PATH-TO-YOUR-DB>

        # upgrade DB schema
        oxl-ansible-webui-manage migrate

----

**Error**: While running the database schema upgrade you see :code:`django.db.utils.OperationalError: duplicate column name` or :code:`django.db.utils.OperationalError: duplicate table name`

**Problem**:

* This should never happen if you are running a release version and did not already run migrations manually.

* Make sure you set the :code:`AW_DB` env-var correctly before running the migrations.

* You will have to find out which migrations were already applied:

  :code:`oxl-ansible-webui-manage showmigrations`

  * Or check your database manually:

    .. code-block:: bash

        sqlite3 <PATH-TO-YOUR-DB>
        SELECT name,applied FROM django_migrations WHERE app = "aw";

  * You can also check the current schema of the table you see mentioned in the error message

    .. code-block:: bash

        sqlite3 <PATH-TO-YOUR-DB>
        .table
        .schema <TABLE>

* Check which migrations are available: :code:`oxl-ansible-webui-cli -a migrations.list`

* With that information you should be able to determine which migrations you can :code:`fake` and which ones to apply.

  .. code-block:: bash

      # migrations that are available and already are applied to the database - can be faked (only last one)
      oxl-ansible-webui-manage migrate --fake aw 0001_v0_0_12

      # you should then be able to apply the un-applied migrations
      oxl-ansible-webui-manage migrate aw 0002_v0_0_13

----

Database Startup Issue
======================

**Error**: While starting AW - you see the error :code:`sqlite3.DatabaseError: database disk image is malformed`

**Problem**:

* The service may have been force-terminated without being able to close the database connection gracefully.

  You can try to re-/move the :code:`aw.db-shm` and :code:`aw.db-wal` files that can be found in the same directory as your database-file.
