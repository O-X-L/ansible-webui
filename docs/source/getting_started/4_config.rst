.. _start_config:

.. |system_settings_dark| image:: ../_static/img/system_settings_dark.webp
   :class: wiki-img-sm-dark

.. |system_settings_light| image:: ../_static/img/system_settings_light.webp
   :class: wiki-img-sm-light

.. include:: ../_include/head.rst

.. include:: ../_include/head_getting_started.rst

==========
4 - Config
==========

**Tip**: You can use the key-combination :code:`ALT + S` to quick-safe your changes.

WebUI
#####

Runtime system configuration can be managed using the WebUI :code:`System - Settings` page.

|system_settings_dark|

|system_settings_light|

----

Jobs
****

Jobs can be managed at the :code:`Home - Jobs` page.

**Tip**: The file-browsing also allows you to use your keyboard. Select using Up/Down/Enter keys and auto-complete input using the Tab key!

----

Permissions, Users, Groups
**************************

See: :ref:`Usage - Privileges <usage_permission>`

----

Repositories
************

See: :ref:`Usage - Repositories <usage_repositories>`

----

Environmental variables
#######################

You can find the currently set environmental variables at the :code:`System - Settings` page.

----

.. _start_config_file:

Config File
***********

You are able to provide the following settings by using a `YAML <https://www.redhat.com/en/topics/automation/what-is-yaml>`_ config-file.

 **WARNING**: If possible - set your secrets as environmental variables. Users that are allowed to execute/modify jobs :ref:`are be able to read the content of the config-file <administration_security_issues>`


* Provide it by flag: :code:`oxl-ansible-webui -c /etc/ansible-webui/config.yml`

* Provide it by env-var: :code:`AW_CONFIG=/etc/ansible-webui/config.yml`

Example config:

.. code-block:: yaml

    # env-vars without the 'AW_' prefix
    DB: '/etc/ansible-webui/aw.db'
    PORT: 8000
    SECRET: 'sflsjklfdsjlfsDlNDIDEÜNfsnfa-ehöajklsfnn,sf,sdfs,i3uo'
    HOSTNAMES: ['webui.ansibleguy.net', 'cname.webui.ansibleguy.net']
    RUN_TIMEOUT: 600
    SSH_KNOWN_HOSTS: '/etc/ansible-webui/known_hosts'

    AUTH: 'saml'
    SAML:
        METADATA_AUTO_CONF_URL: 'https://<YOUR-IDP>/metadata'
        ...

Docker usage:

.. code-block:: bash

    # safe config to /etc/ansible-webui/config.yml on your host system
    sudo docker run -d ... --env AW_CONFIG=/etc/aw/config.yml --volume /etc/ansible-webui/:/etc/aw/ oxlorg/ansible-webui:latest

----

Settings
********

Only Env-Vars
=============

Some settings are only available as environmental variables.

* **AW_SECRET**

  Define a secret key to use for cookie and password encryption.

  By default it will be re-generated at service restart.

  It **has to be set** for job-secrets like passwords to be loadable after restart.

  It has to be **at least 30 characters** long!

  **WARNING**: If possible - set this secret as environmental variable. Users that are allowed to execute/modify jobs :ref:`are be able to read the content of the config-file <administration_security_issues>`


* **AW_ADMIN**

  Define the user-name for the initial admin user.


* **AW_ADMIN_PWD**

  Define the password for the initial admin user.


* **AW_PROXY**

  Set if Ansible-WebUI is operated behind a proxy-server.


* **AW_HOSTNAMES**

  Set a comma-separated list of hostnames that are in use and should be trusted. If not set you might encounter 'CSRF' errors.


* **AW_DB_TYPE**

  The type of database to use. Default: :code:`sqlite`

  Choices: :code:`mysql`, :code:`psql`

  See also: :ref:`Install Notes <administration_service_install_db>`


* **AW_DB**

  Define the path where the SQLite3 database is placed. Default: :code:`${HOME}/.config/ansible-webui/aw.db`

  If not SQLite:

  Database to use. Can also be an `Easy Connect string or DSN <https://docs.djangoproject.com/en/5.2/ref/databases/#full-dsn-and-easy-connect>`_.


* **AW_DB_HOST**

  Database hostname/DNS/IP.


* **AW_DB_SOCKET**

  Alternative to AW_DB_HOST when using MariaDB/MySQL


* **AW_DB_PORT**

  Database port.


* **AW_DB_USER**

  User to use for DB-authentication.


* **AW_DB_PWD**

  Password to use for DB-authentication.


* **AW_PORT**

  Port to listen on. Default: :code:`8000`


* **AW_LISTEN**

  IP Address to listen on. Default: :code:`127.0.0.1`


* **AW_SSL_CERT**

  Optionally provide the path to a ssl certificate to use. Use a (full-)chain if not self-signed.

  **WARNING**: You should use a proxy in front of this application in production setups.


* **AW_SSL_KEY**

  Optionally provide the path to an unencrypted ssl key to use.

  **WARNING**: You should use a proxy in front of this application in production setups.


* **AW_AUTH**

  Choose the authentication mode you want to use.

  One of :code:`saml`, :code:`ldap` or :code:`local`. Default: :code:`local`

  If the mode is set to :code:`saml` or :code:`ldap` - you need to define its config inside the config file.

  For non-local auth you will have to install the dependencies: :code:`oxl-ansible-webui[saml]` or :code:`oxl-ansible-webui[ldap]`


* **AW_WEB_WORKERS**

  The number of gunicorn web-workers to spawn. Default: (CPU-cores * 2) + 1


* **AW_DB_OPTIONS**

  Optional provide `Django DB-options <https://docs.djangoproject.com/en/6.1/ref/databases/>`_ for MySQL/MariaDB or PSQL. Have to be supplied in JSON-format.


* **AW_URL_BASE_PREFIX**

  Optional provide a URL sub-location/prefix to run the web-application under.

  Example: The value "`/example`" results in the login-page location to be "`/example/a/login`"


General System Settings
=======================

These settings are also configurable using the WebUI.

* **AW_PATH_LOG**

  Define the path where full job-logs are saved. Default: :code:`${HOME}/.local/share/ansible-webui/`


* **AW_PATH_RUN**

  Base directory for `Ansible-Runner runtime files <https://ansible.readthedocs.io/projects/runner/en/latest/intro/>`_. Default: :code:`/tmp/ansible-webui/`


* **AW_PATH_PLAY**

  Path to the `Ansible base/playbook directory <https://docs.ansible.com/ansible/2.8/user_guide/playbooks_best_practices.html#directory-layout>`_. Default: current working directory (*when executing ansible-webui*)


* **AW_RUN_TIMEOUT**

  Timeout for the execution of a playbook in seconds. Default: 3.600 (1h)
  You might want to lower this value to a sane value for your use-cases.


* **AW_SSH_KNOWN_HOSTS**

  Define the path to the known-hosts file that should be used. You can use :code:`${AW_PATH_PLAY}` to reference paths relative to your playbook base-directory!

  Default: None - fallback to user defaults

  Default in docker: :code:`${AW_PATH_PLAY}/known_hosts`


* **AW_TIMEZONE**

  Override the timezone used.

  Default is the system timezone.

  Fallback value is :code:`UTC` if all others are invalid.


* **AW_EXECUTOR**

  Set the Ansible-Executor library to use.

  You can choose between:

  * Value :code:`0`: a modified version of the RedHat `ansible-runner <https://github.com/ansible/ansible-runner>`_

  * Value :code:`1`: our own open-source project `oxl-ansible-executor <https://github.com/O-X-L/ansible-executor>`_ (*better integration*)

  Default: :code:`1`


* **AW_ENGINE**

  Set the Engine that should be used to execute Ansible.

  Containerized execution is more secure as it is isolated from the web-service and database!

  Currently this option is only valid when using the :code:`oxl-ansible-executor`.

  Choices:

  * :code:`0` => Local execution (*default*)
  * :code:`1` => Docker container
  * :code:`2` => Podman container


* **AW_CT_IMAGE**

  Optional: Container-image to use with docker/podman execution-engines.

  Use `the default-image of oxl-ansible-executor <https://github.com/O-X-L/ansible-executor/blob/latest/src/oxl_ansible_executor/container/Dockerfile_fallback>`_ as a template.


* **AW_ARA_SERVER**

  Configure the URL of the `ARA server <administration_integrations>` to send ansible-execution-logs to.


Advanced Settings
=================

Normal users might not have to use these.

* **AW_SESSION_TIMEOUT**

  Timeout for WebUI sessions in seconds. Default: 43.200 (12h)


* **AW_SESSION_EXPIRE_AT_BROWSER_CLOSE**

  If WebUI sessions should be terminated whenever the user closes the browser. Default: True


* **AW_DEBUG**

  Enable debug output.

  This debug mode **SHOULD ONLY BE ENABLED TEMPORARILY**! It could possibly open attack vectors.


* **AW_AUDIT**

  Enable permission-audit output.

  If you are scheduling jobs, it will write many logs.


* **AW_SERVE_STATIC**

  If defined - the built-in static-file serving is disabled.

  Use this if in production and a `proxy like nginx <https://docs.nginx.com/nginx/admin-guide/web-server/serving-static-content/>`_ is in front of the Ansible-WebUI webservice.


* **AW_DB_MIGRATE**

  Define to disable automatic database schema-upgrades.

  After upgrading the module you might have to run the upgrade manually:

  .. code-block:: bash

       # if running non-release version
       oxl-ansible-webui-manage makemigrations
       oxl-ansible-webui-manage makemigrations aw

       # all
       oxl-ansible-webui-manage migrate


* **AW_ENV**

  **Only in development**.

  If unset or value is neither :code:`dev` nor :code:`staging` the webservice will be in production mode.

  :code:`staging` mode is close to production behavior.


* **AW_DOCKER**

  Used to notify the software that it is running inside a docker container. Needed for listen port.

----

Usage
*****

Environmental variables can be set before/when starting Ansible-WebUI.

With basic setup:

.. code-block:: bash

    export AW_SECRET=aaaaaaaaaaaaaaaaaaaaabaaaaaaaaaaaaa
    export AW_PROXY=1
    oxl-ansible-webui

    # OR

    AW_SECRET=aaaaaaaaaaaaaaaaaaaaabaaaaaaaaaaaaa oxl-ansible-webui

When using Docker:

.. code-block:: bash

    docker run -d --name ansible-webui --env AW_SECRET=aaaaaaaaaaaaaaaaaaaaabaaaaaaaaaaaaa --env AW_PROXY=1 ...

When running as Systemd service:

.. code-block:: bash

    # add inside the '[Service]' area of the service-config-file
    EnvironmentFile=/etc/ansible-webui/env.txt

    # add variables to the file
    echo 'AW_SECRET=aaaaaaaaaaaaaaaaaaaaabaaaaaaaaaaaaa' >> /etc/ansible-webui/env.txt
    echo 'AW_PROXY=1' >> /etc/ansible-webui/env.txt

    # make sure the access is limited so your secret(s) are safe
    chown root /etc/ansible-webui/env.txt
    chmod 600 /etc/ansible-webui/env.txt
