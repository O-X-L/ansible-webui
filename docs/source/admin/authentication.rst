.. _administration_auth:

.. include:: ../_include/head.rst

==============
Authentication
==============

In case your primary authentication method is not working for some reason - you can enter the application with a local user at: :code:`/a/login/fallback`

.. _administration_auth_saml:

SAML SSO
########

**Tested config examples**: `Google Workspace <https://github.com/O-X-L/ansible-webui/blob/latest/examples/saml_google_workspace.yml>`_

This app is integrating the `django-saml2-auth-community <https://github.com/mostafa/django-saml2-auth>`_ (indirect `pysaml2 <https://github.com/IdentityPython/pysaml2>`_).

If you have troubles with getting SAML to work - check out :ref:`Administration - Troubleshooting - SAML <administration_troubleshooting_saml>`

----

Setup
*****

1. Add the :code:`SAML` config-block to your config-file. See: :ref:`Getting Started - Config - File <start_config_file>`

  For options see: `Module settings <https://github.com/mostafa/django-saml2-auth?tab=readme-ov-file#module-settings>`_

  Example:

  .. code-block:: yaml

      HOSTNAMES: '<YOUR-DOMAIN>'
      AUTH: 'saml'
      SAML:
          METADATA_AUTO_CONF_URL: 'https://<YOUR-IDP>/metadata'
          # METADATA_LOCAL_FILE_PATH: '/etc/ansible-webui/saml-metadata.txt'

          # replace with your scheme, domain and port!
          ASSERTION_URL: 'https://<YOUR-DOMAIN>:443'
          ENTITY_ID: 'https://<YOUR-DOMAIN>:443/a/saml/acs/'
          DEFAULT_NEXT_URL: 'https://<YOUR-DOMAIN>:443'
          ALLOWED_REDIRECT_HOSTS:
              - '<YOUR-DOMAIN>'

          CREATE_USER: true
          NEW_USER_PROFILE:
              USER_GROUPS: []  # The default group name when a new user logs in
              ACTIVE_STATUS: true
              STAFF_STATUS: true  # allow user to view 'System - Admin' page
              SUPERUSER_STATUS: false  # full system admin privileges

          ATTRIBUTES_MAP:  # email or username and token are required!
              # mapping: django => IDP
              email: 'email'
              username: 'email'
              token: 'id'
              # optional:
              first_name: 'firstName'
              last_name: 'lastName'
              groups: 'Groups'  # Optional

          DEBUG: false  # DO NOT PERMANENTLY ENABLE!

          GROUPS_MAP:  # map IDP groups to django groups
              'IDP GROUP': 'AW Job Managers'

          # NAME_ID_FORMAT: 'user.email'
          # KEY_FILE: '/etc/ansible-webui/saml.key'
          # CERT_FILE: '/etc/ansible-webui/saml.crt'

2. SSO identity provider settings:

  **ACS URL**: :code:`http://localhost:8000/a/saml/acs/`

  **Entity ID/Audience URL**: :code:`http://localhost:8000/a/saml/acs/`

  Note: Replace *http://localhost:8000* with your scheme, domain and port


3. For non-Docker setups: Install the :code:`xmlsec` package that is used internally (see: `details <https://github.com/IdentityPython/pysaml2?tab=readme-ov-file#external-dependencies>`_)


You should now be able to see :code:`[INFO] [main] Using Auth-Mode: saml` logged on startup.

----

Docker
******

Example:

.. code-block:: bash

    # save all needed SAML files to /etc/ansible-webui/ on your host system
    sudo docker run -d --name ansible-webui --publish 127.0.0.1:8000:8000 --env AW_CONFIG=/etc/aw/config.yml --volume /etc/ansible-webui/:/etc/aw/ oxlorg/ansible-webui:latest
