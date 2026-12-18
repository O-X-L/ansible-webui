# Changelog

## Version 1

tbd

----

## Version 0

### 0.9.8

Features:

* Make gunicorn web-worker count configurable [#130](https://github.com/O-X-L/ansible-webui/issues/130)
* LDAP-Authentication (optional dependency) [#44](https://github.com/O-X-L/ansible-webui/issues/44)
* Make django db-options configurable [#131](https://github.com/O-X-L/ansible-webui/issues/131)
* Alphabetically sort dropdown-options [#115](https://github.com/O-X-L/ansible-webui/issues/115)
* Redirect to the initially requested page after login [#129](https://github.com/O-X-L/ansible-webui/issues/129)
* Enable running the app in a webserver sub-location [#38](https://github.com/O-X-L/ansible-webui/issues/38)

Fixes:

* Prevent dropdown-options from being cut-off in forms [#100](https://github.com/O-X-L/ansible-webui/issues/100)
* Fix wrong finish-time shown in emails (timezone) [#111](https://github.com/O-X-L/ansible-webui/issues/111)
* Allow removal of the last extra-var in the job-edit view [#117](https://github.com/O-X-L/ansible-webui/issues/117)
* Fix database-connection leak for long-running jobs [#132](https://github.com/O-X-L/ansible-webui/issues/132)
* Fix logs-view not opening automatically for "All Jobs" section [#129](https://github.com/O-X-L/ansible-webui/issues/129)
* Migrated the executor [ansible-runner](https://github.com/ansible/ansible-runner) from mode/driver "pexpect" to "subprocess" [#52](https://github.com/O-X-L/ansible-webui/issues/52)

  * Changed default-executor to "oxl-ansible-executor" because of better/cleaner integration.

Chore:

* Migrated Django-Plugin for SAML-authentication [#121](https://github.com/O-X-L/ansible-webui/issues/121)

----

### 0.9.7

Features:

* Enable users to configure session-expiration on browser-close via env-variable or config-file [#119](https://github.com/O-X-L/ansible-webui/issues/119)
* Save/handle user-language on the backend [#116](https://github.com/O-X-L/ansible-webui/issues/116)
* Email-plugin handles username=email [#122](https://github.com/O-X-L/ansible-webui/issues/122)


Fixes:

* Improved page-loading [#95](https://github.com/O-X-L/ansible-webui/issues/95)
* Ensure users do not get alerted multiple times for a single execution [#80](https://github.com/O-X-L/ansible-webui/issues/80)
* Do not trigger git-repo-update for all jobs in job-list-view - only when job is opened [#123](https://github.com/O-X-L/ansible-webui/issues/123)


Chore:

* Bumped Django version from 5.1 to 5.2

----

### 0.9.6

Features:

* Implemented playbook-execution-stats for [oxl-ansible-executor](https://github.com/O-X-L/ansible-executor/issues/1)
* Implemented limit-suggestions for execution-form [#82](https://github.com/O-X-L/ansible-webui/issues/82)
* Minor adjustments of limit-suggestions and file-browsing input-field-widgets
* Enable users to provide ARA-server URL via env-variable or config-file [#108](https://github.com/O-X-L/ansible-webui/issues/108)
* Prompt user for confirmation when deleting entries [#109](https://github.com/O-X-L/ansible-webui/issues/109)

Fixes:

* Don't reload system-settings while user is editing [#99](https://github.com/O-X-L/ansible-webui/issues/99)
* Updated inventory-list logic to allow for dynamic-inventories [#89](https://github.com/O-X-L/ansible-webui/issues/89)
* Form-submit not working after a previous validation-error
* Job-specific extra-vars not merged with execution-prompt-vars [#112](https://github.com/O-X-L/ansible-webui/issues/112)

Project:

* Cleanup: Separated some frontend-logic of list- & form-views into components

----

### 0.9.5

Features:

* Implemented containerized execution-engine - docker & podman [#71](https://github.com/O-X-L/ansible-webui/issues/71) & [ansible-executor #2](https://github.com/O-X-L/ansible-executor/issues/2)
* Disable schedule when cloning jobs [#105](https://github.com/O-X-L/ansible-webui/issues/105)
* Show entry-name in edit-form title
* Added execution finish-time & duration to log-view 
* Enabled supplying extra-vars in key-value pairs/structured JSON [#104](https://github.com/O-X-L/ansible-webui/issues/104)

Fixes:

* Don't reload edit-forms if some entry-status changed [#99](https://github.com/O-X-L/ansible-webui/issues/99)
* Better handling for job-execution log-redirect [#97](https://github.com/O-X-L/ansible-webui/issues/97)
* Double form-submit on save with ALT+S
* Changed Job-Form section-titles to use language-codes

Project:

* Remove hotfix-versions from docker-image-tags [#98](https://github.com/O-X-L/ansible-webui/issues/98)

----

### 0.9.4

Fixes:

* Fix possible repository create/update race-condition
* Log errors on background-create/update for repositories
* Add missing job-cancel logic for [oxl-ansible-executor](https://github.com/O-X-L/ansible-executor) [#52](https://github.com/O-X-L/ansible-webui/issues/52)
* Ensure status of canceled executions is set to 'stopped'

Features:

* Add execution-status 'canceled' to Logs-UI

----

### 0.9.3

Fixes:

* Correct buttons and info-popups after filtering entries via search [#90](https://github.com/O-X-L/ansible-webui/issues/90)
* Fix for environment-info search-filter
* Allow for the usage of `=` characters in environment-variable values [#56](https://github.com/O-X-L/ansible-webui/issues/56)

Features:

* Add option to set default-value for execution-prompt choices/dropdown [#93](https://github.com/O-X-L/ansible-webui/issues/93)
* Add buttons to log-view for job-rerun and job-edit [#94](https://github.com/O-X-L/ansible-webui/issues/94)
* Add button for 'open logs after start' to execution-form [#94](https://github.com/O-X-L/ansible-webui/issues/94)
* Implemented [oxl-ansible-executor](https://github.com/O-X-L/ansible-executor) as alternative execution-library to [ansible-runner](https://github.com/ansible/ansible-runner) [#52](https://github.com/O-X-L/ansible-webui/issues/52)

----

### 0.9.2

Fixes:

* Added missing command-execution-timeout option to repository-form [#83](https://github.com/O-X-L/ansible-webui/issues/83)
* Unable to edit alert when no jobs were set [#60](https://github.com/O-X-L/ansible-webui/issues/60)
* Dashboard unable to load stats [#85](https://github.com/O-X-L/ansible-webui/issues/85)


Features:

* Migrated dashboard from ChartJS to Apache-ECharts

----

### 0.9.1

Fixes:

* Numeric env-var values leading to error [#66](https://github.com/O-X-L/ansible-webui/issues/66)
* MySQL/MariaDB-client may throw connection-error when writing audit-logs [#49](https://github.com/O-X-L/ansible-webui/issues/49)
* Error when pressing download button for Git-repositories that require credentials [#68](https://github.com/O-X-L/ansible-webui/issues/68)
* Log-color for higher-verbosity [#74](https://github.com/O-X-L/ansible-webui/issues/74)
* Alert-plugin error for users that have never logged-in [#73](https://github.com/O-X-L/ansible-webui/issues/73)
* Create missing directories [#72](https://github.com/O-X-L/ansible-webui/issues/72)
* Security: Pass git authentication-secret via env-var instead of cli-arg [#76](https://github.com/O-X-L/ansible-webui/issues/76)
* Weird scrollbar behavior [#33](https://github.com/O-X-L/ansible-webui/issues/33)

Features:

* Write login/logout events to audit-log [#49](https://github.com/O-X-L/ansible-webui/issues/49)
* Write job-executions (ad-hoc and scheduled) to audit-log [#49](https://github.com/O-X-L/ansible-webui/issues/49)
* Fixed issue with ansible-runner usage [ansible-runner #1398](https://github.com/ansible/ansible-runner/issues/1398) - changed back to official runner
* Security: Clean temporary job-credentials before starting job
* API & Frontend to add and manage SSH-hostkeys [#77](https://github.com/O-X-L/ansible-webui/issues/77), [#6](https://github.com/O-X-L/ansible-webui/issues/6)
* API & Form-integration for inventory-list (limit-field suggestions) [#78](https://github.com/O-X-L/ansible-webui/issues/78), [#29](https://github.com/O-X-L/ansible-webui/issues/29)
* Playbook- & Inventory-File autocomplete and filtering [#69](https://github.com/O-X-L/ansible-webui/issues/69)
* UI: Lowered table-row height for better overview
* UI: German translations

----

### 0.9.0

Fixes:

* Dashboard Status-Query Endless-Loop
* Allow for different SSH-Key headers [#36](https://github.com/O-X-L/ansible-webui/issues/36)

Features:

* API and Form to Ansible-Vault-Encrypt data [#7](https://github.com/O-X-L/ansible-webui/issues/7)
* Spanish translations [#54](https://github.com/O-X-L/ansible-webui/issues/54)
* Security: Audit logging of all create/update/delete/execute actions performed by users [#49](https://github.com/O-X-L/ansible-webui/issues/49)
* Ability to use direct links to jobs and execution-logs [#58](https://github.com/O-X-L/ansible-webui/issues/58)

----

### 0.8.9

Fixes:

* Git-Origin not accepting long URLs (100 => 500 characters)
* Verbosity missing from Execution-Dialogue [#47](https://github.com/O-X-L/ansible-webui/issues/47)
* Fix Job-Edit File-Browsing caching repository-content

Features:

* Add overview over all jobs to logs-view
* Enable users to set the number of execution-logs to fetch
* Enable users to delete existing job-executions and their logs

----

### 0.8.8

Fixes:

* Job-Edit execution-prompt-toggles always reset [#34](https://github.com/O-X-L/ansible-webui/issues/34)

----

### 0.8.7

Fixes:

* Git-Repository hooks [#31](https://github.com/O-X-L/ansible-webui/issues/31)

----

### 0.8.6

Features:

* Reimplemented `System - Permissions` page
* Permission-audit logging 

Fixes:

* Better handling for execution-errors in logs-view
* MariaDB/MySQL connection-timeout fixes [#27](https://github.com/O-X-L/ansible-webui/issues/27)
* Git-Repository hooks & log-files [#31](https://github.com/O-X-L/ansible-webui/issues/31)

----

### 0.8.5

Fixes:

* Migrate long VARCHAR fields to TEXT

----

### 0.8.4

Features:

* Bumped [AWS-SSM to version 1.2.707.0](https://github.com/aws/session-manager-plugin/releases/tag/1.2.707.0) (*Docker image oxlorg-ansible-webui-aws*)
* Security: Added job-queue validation

  This lowers the danger of an attack-vector that would utilize DB-write-access to execute jobs.

* Reimplemented `System - Environment` page
* Reimplemented `Alerts` page
* Frontend optimizations for mobile devices/small screens
* Improved logs-view
* Quick-save by pressing `Alt + S`

Fixes:

* Security: Hide DB-Password from System-Config view
* Issue when switching between Jobs in logs-list
* Multiple MariaDB/MySQL/PSQL fixes [#27](https://github.com/O-X-L/ansible-webui/issues/27)
* Frontend Cache-Invalidation on Version-Change

----

### 0.8.3

Fixes:

* Corrected Execution Failed-state
* Scrolling on mobile/small screens [#21](https://github.com/O-X-L/ansible-webui/issues/21)
* Show Execution errors on logs-view
* Credentials update-issues
* Load config-file before 'manage' actions
* Startup-Errors when using MariaDB/PSQL [#27](https://github.com/O-X-L/ansible-webui/issues/27)
* Regex-validation for Execution-prompts

Features:

* Ability to change Dashboard Stats-Time-Period

----

### 0.8.2

Fixes:

* Quote value of prompted extra vars [#23](https://github.com/O-X-L/ansible-webui/issues/23)
* SAML Authentication fixes [#4](https://github.com/O-X-L/ansible-webui/issues/4)
* Execution-issues from cli [#25](https://github.com/O-X-L/ansible-webui/issues/25)

Features:

* Ability to supply one-off credentials at execution [#18](https://github.com/O-X-L/ansible-webui/issues/18)
* MariaDB, MySQL and PostgreSQL Support [#24](https://github.com/O-X-L/ansible-webui/issues/24)
* Passing AW username & email as env-vars to Ansible [#5](https://github.com/O-X-L/ansible-webui/issues/5)

Chore:

* Cleaned-up Credentials-API

----

### 0.8.1

* Completely refactored frontend (SvelteJS & TailwindCSS)
* Permission checks for scheduled jobs (job-owners) [c40f049c](https://github.com/O-X-L/ansible-webui/commit/c40f049c6a248ec682bbb03bf25dff4632381d91)
* Fix for job-form file-browsing when using isolated git-repo [#19](https://github.com/O-X-L/ansible-webui/issues/19)
* Updated some API endpoints
* Implemented new Stats-Endpoint
* Some basic charts on the WebUI dashboard 
* Logging of user logon/logoff/failed-logon

**BREAKING CHANGES**:

* Existing **Execution Prompts** are NOT compatible!
  You will have to manually re-configure them.
* Existing **Permissions** are NOT compatible!
  In this version the permission-system is only configurable using the Django-Admin interface.
  It will be refactored in the next releases [#15](https://github.com/O-X-L/ansible-webui/issues/15)

----

### 0.0.25

* Handle edge-case error of schedule
* Handle jobs without credentials
* Cleanup execution status if thread stopped
* Fix editing of credentials (*ssk-key invalid*)

----

### 0.0.24-3

* Disable data-refresh if in background
* Allow to save current form by using SHIFT+S
* Add missing become- and connect-user

----

### 0.0.24-2

* Cleanup job-stati on startup
* Fix Log-view expand-on-waiting behavior
* Fix known_hosts cli-argument

----

### 0.0.24

* Fix for Nginx config-example
* Fix for Log-Directory creation
* Enable SSH host-key checking by default (*ansible-runner seem to disable it by default*) 
* Enhanced Buttons of Log Live-View
* Git-Repository Cleanup-Hook (Post Job-Run)
* Refactored runtime secret-handling ([ansible-runner](https://ansible.readthedocs.io/projects/runner/en/latest/intro))
* Disabling quick-execution button if custom-execution form is open

----

### 0.0.23

* Fix for possible XSS
* Implemented [Content-Security-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP) to protect against XSS and injections
* Migrated vendor CSS/JS to be included in the package
* Option to enforce execution prompts
* Fix use of GitHub private repositories

----

### 0.0.22

* Improved [custom execution prompts](https://webui.ansibleguy.net/usage/jobs.html#execute)

----

### 0.0.21

* Added [validation against XSS](https://github.com/ansibleguy/webui/issues/44)
* Execution prompts/forms to provide job overrides

----

### 0.0.20

* Fixes for Alert Mails

----

### 0.0.19

* Enhanced graceful stop
* Alerting
  * E-Mail
  * Plugin System
* Credential categories
* Fix for SSH-RSA key usage (*error in libcrypto*)
* Fix for [Log-View API usage](https://github.com/ansibleguy/webui/issues/36)

----

### 0.0.18

* Support for Config-File
  * Moved SAML config to general Config-File
* Added Execution-Duration to UI
* Allow to save Username at Login-Form
* Multiple fixes for UI
* Increased maximum execution-command length

----

### 0.0.17

* [Integration for SAML-SSO Identity Providers](https://webui.ansibleguy.net/usage/authentication.html)

----

### 0.0.16

* Job-Form Selection
  * Auto-Completion via Tab-Key
  * Select using Up/Down/Enter Keys
* Ability to clone existing jobs
* Ability to sort jobs and repositories
* Split-up Repository Forms
* Fix for Git-Clone Depth

----

### 0.0.14 / 0.0.15

* SQLite connection optimizations
* Database version-upgrade enhancements
* Allow to change listen address
* Fixed DB-migrations for PIP-based installation

----

### 0.0.13

* Multiple UI improvements
  * Job Form
  * Logs UI
  * Added timezone to datetime
  * Style non-existent log-files
* HTTPS support
* [ARA config integration](https://webui.ansibleguy.net/usage/integrations.html)
* Global Environmental-Variables for Jobs

----

### 0.0.12

* Better [Trademark compliance](https://github.com/ansible/logos/blob/main/TRADEMARKS.md#53-unpermitted-uses-we-consider-infringing)
* Support for custom Logo
* Minor fixes

----

### 0.0.10 / 0.0.11

**Features:**

* Git Repository support - `Jobs - Repositories` UI
* Form-Validation enhancements
  * Checking if provided file/directory exists
  * Enhanced job-file file-browsing
* Privilege System - Manager Groups
* Password-Change UI
* Docker
  * Support to [run as unprivileged user](https://webui.ansibleguy.net/usage/docker.html#unprivileged)
  * [Image with AWS-CLI support](https://webui.ansibleguy.net/usage/docker.html#aws-cli-support)
* Enhanced handling of [SQLite Write-Locks](https://github.com/ansibleguy/webui/issues/6)


### 0.0.9

**Features:**

* `System - Config` UI
* Support for SSH `known_hosts` file

**Fixes:**

* Dark-Mode fixes
* Multiple fixes for SSH connections

----

### 0.0.8

* Credentials
  * Global/Shared credentials
  * User-specific credentials
  * Credential permissions
* Basic Integration Tests
* Support for dockerized deployments
* Support to run behind Proxy (Nginx tested)
* Dynamic pulling of UI data using JS

----

### 0.0.7

* Job Permissions
* Job Output UI
* Refactored UI to use Ajax for dynamic Updates
* System - Environment UI

----

### 0.0.6

* Job Logs
  * Realtime following of Output
* Ability to stop running jobs
* Fixes for secret handling

----

### 0.0.5

* [Ansible-Runner](https://ansible.readthedocs.io/projects/runner/en/latest/python_interface/) integration
  * Ability to execute simple playbooks successfully
* Scheduled jobs working
* Manual job execution using UI and API working
* Job-Management UI with basic result stats
* Job-Secrets are saved encrypted

----

### 0.0.4

* Very basic job management
* Scheduler to run jobs by cron-based expressions
* Queue to process manually triggered jobs
