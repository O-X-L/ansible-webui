from os import environ

from api import seed_data, seed_execution_jobs
from driver import DRIVER, save_artifacts
from suites import auth, navigation, existence, actions, execution


def main():
    try:
        seeded = seed_data()
        exec_ids = seed_execution_jobs()

        auth.login_failure()
        auth.login(environ['AW_ADMIN'], environ['AW_ADMIN_PWD'])

        navigation.test_get_locations()
        existence.test_existence()

        actions.test_job_form()
        actions.test_credential_lifecycle(seeded)
        actions.test_vault_encrypt(seeded)
        actions.test_repository_crud(seeded)
        actions.test_alert_crud(seeded)
        actions.test_permission_crud(seeded)
        actions.test_apikey_crud(seeded)
        actions.test_settings_and_env(seeded)

        execution.test_execution_basic(exec_ids)
        execution.test_execution_options(exec_ids)
        execution.test_execution_limit_required(exec_ids)
        execution.test_execution_extra_vars_validation(exec_ids)
        execution.test_execution_prompt_var(exec_ids)
        execution.test_execution_stop(exec_ids)
        execution.test_execution_stop_from_logs(exec_ids)
        execution.test_execution_failure_and_logs(exec_ids)

        auth.logout()

    except Exception:
        save_artifacts()
        raise

    finally:
        DRIVER.quit()


if __name__ == '__main__':
    main()
