# Contribute

Contributions are very welcome!

We're also open to allow co-maintainers.

## What to contribute?

* [Find and report issues/bugs](https://github.com/O-X-L/ansible-webui/issues/new)
* [Translations](https://github.com/O-X-L/ansible-webui/blob/latest/CONTRIBUTE.md#translations) for your language(s)
* Add [Integration-Tests](https://github.com/O-X-L/ansible-webui/tree/latest/test/integration) for Web-UI, API and Job-Execution
* Add Unit-Tests (*pytest*)
* [Start Discussions about Implementations/Optimizations](https://github.com/O-X-L/ansible-webui/discussions/new/choose)
* Please: when creating PR's make sure to keep them as small as possible (while still grouping the required changes together) - as this makes reviewing much easier & faster!

----

## Details

Details are covered in [the Development-Documentation](https://ansible-webui.OXL.app/development/1_intro.html)

Read into the [Troubleshooting Guide](https://ansible-webui.OXL.app/admin/troubleshooting.html) to get some insight on how the stack works.

----

## LLM-supported development

If LLM-generated/-supported changes are contributed - please add this as "notice" to the PR for transparency!

You can use `scripts/dev-llm-container.sh` & corresponding `docker/DockerfileDevLLM` which has all the required dependencies installed. It uses OpenCode which works with all the common API-providers and some local models. But you can of course also use other harnesses.

Please make sure the LLM-agent reads the `Agent.md` so it has the required context.

----

## Review Actions

These workflow-actions can only be triggered by project maintainers.

* Comment on PR starting with "`/review`"

  Triggers the review-bot (*currently using Deepseek as LLM*)

  Workflow: `.github/workflows/review-bot.yml`

* Comment on PR containing "`/change-summary`"

  Triggers the creation of a PR change-summary comment (*containing table that categorizes the changes for a brief/quick overview of what the PR contains*)

  Workflow: `.github/workflows/review-change-summary.yml`
