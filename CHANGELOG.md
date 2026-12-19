# Change log

## Version 22.3.2 (2026-12-19)

- Fix "cannot increase buffer" warning

## Version 22.3.1 (2026-12-14)

- Use tutor.env.escape_template to escape do command arguments. Requires Tutor >= 22.0.5

## Version 22.3.0 (2026-12-14)

- Upgrade ELT and backend to support AWS authorization fallback chain if credentials are unset. Enable pod identity mapping for fluent bit in EKS.

## Version 22.2.0 (2026-12-03)

- Support multi URI in MongoDB connections for Open edX (panorama-elt v1.1.0)

## Version 22.1.1 (2026-11-17)

- Update MFE version release/verawood/v20261117

## Version 22.1.0 (2026-10-27)

- Set default values for memory requests and limits for the ELT job.
- Randomize the minute to run the ELT job

## Version 22.0.2 (2026-10-05)

- New release

## Version 22.0.1a1 (2026-10-05)

- fix: ERROR: Constraints cannot have extras

## Version 22.0.0 (2026-10-05)

- feat: Support Tutor 22 / Open edX Verawood while keeping Panorama as a standalone MFE.
- feat: Add native frontend-base desktop and mobile navigation alongside existing standalone MFE slots. Check backend access grants and refresh link visibility when authentication changes.
- fix: Use Panorama-specific JavaScript import aliases to avoid collisions with other plugins, and omit legacy navigation patches from frontend-base compatibility files.
- fix: Apply `PANORAMA_MFE_ENABLED` consistently to app registration, navigation, backend installation/settings and initialization. Refresh tutor-mfe registry caches after loading configuration.
- fix: Skip backend migrations in DEMO mode and when the MFE is disabled. Apply committed migrations only; remove initialization-time `makemigrations`.
- fix: Respect `ENABLE_HTTPS` in production Panorama URLs while retaining the standalone development port.
- feat: Make the backend PyPI version and MFE/extractor Git repositories and references configurable for testing. Default the MFE to the Verawood release branch.
- fix: Constrain backend dependency installation to the target platform's `requirements/edx/base.txt` and verify the installed environment with `pip check`.
- build: Complete the Hatch/PEP 621 packaging migration, remove conflicting `setup.py` metadata, and include templates, patches, slot definitions, tests and documentation in distribution artifacts.
- build: Use Python 3.12 for the Tutor extractor image, install its dependency lock and package, and retain cron and legacy script support.
- fix: Prevent overlapping extraction CronJobs, add configurable retry and execution deadlines, bound job history, and apply memory requests/limits to recurring jobs as well as one-off jobs.
- fix: Shell-quote table selections passed to extractor commands.
- build: Upgrade AWS for Fluent Bit to digest-pinned 3.4.15 (Fluent Bit 5.0.9), removing unnecessary AWS CLI installation and OS-wide updates.
- fix: Use built-in Docker/CRI multiline parsing and remove the unused custom Docker parser. Preserve cluster-wide LMS log collection, worker exclusion, existing tracking-event regexes and consumer S3 paths; enable the DaemonSet in only one site per cluster.
- feat: Persist Fluent Bit tail offsets and pending S3 uploads for Kubernetes and Compose. Scope Kubernetes state directories and cluster RBAC names to the collector installation; document removal of legacy cluster RBAC objects during upgrade.
- fix: Make tail memory, physical-line size and S3 spool limits configurable, bound Kubernetes metadata buffers, skip oversized lines to continue collection, and render the configured log level.
- fix: Drop records without a parsed event before S3 output and remove the ineffective multipart chunk-size option from PutObject uploads.
- test: Add regression coverage for mode/configuration combinations, navigation access and authentication changes, generated plugin configuration, and Fluent Bit replay/local S3 delivery. Document validation results and remaining staging checks.

## Version 21.3.0 (2026-08-27)
- feat: Hide the Panorama link if PANORAMA_ENABLE_STUDENT_VIEW=False and the user is not admin.

## Version 21.2.4 (2026-08-11)
- Add variables to configure Fluentbit daemonset's memory and cpu requests and limits.

## Version 21.2.3 (2026-08-06)
- Updated to fit the new Tutor k8s patches spec.

## Version 21.2.2 (2026-07-08)
- Add openedx_progress_coursecompletionsummary table
- Use elt v1.0.1. Fix failing when a table does not exist in mysql

## Version 21.2.1 (2026-06-29)

- Use frontend-app-panorama version release/ulmo/20260624: Fix student view error

## Version 21.2.0 (2026-06-24)

- Use frontend-app-panorama version release/ulmo/20260624

## Version 21.1.1 (2026-04-21)

- Use secondary menu in learner dashboard

## Version 21.0.1 (2026-04-09)

- Remove Panorama menu from non authenticated MFEs (especially catalog)

## Version 21.0.0 (2026-04-07)

- chore: upgrade Tutor compatibility to `21.x`
- chore: upgrade Panorama backend and MFE git tags for the Ulmo
- chore: update development requirements to Tutor `21.0.2` and Tutor MFE `21.0.0`

## Version 20.0.5 (2026-04-02)

- chore: upgrade Panorama MFE to open-release/teak/v20260401

## Version 20.0.4 (2026-03-31)

- chore: after a tagged release, build the Tutor `panorama` image in GitHub Actions and push it to Docker Hub after `tutor config save`
- chore: upgrade backend to 20.0.4

## Version 20.0.3 (2026-03-30)

- chore: upgrade backend to 20.0.3

## Version 20.0.2 (2026-03-30)

- chore: upgrade backend to 20.0.2

## Version 20.0.1 (2026-03-30)

- feat: add local development automation with a `Makefile` and pinned dev requirements
- feat: add GitHub Actions test and publish workflows aligned with the current plugin maintenance flow
- ref: adopt `pyproject.toml`-based builds while keeping package metadata aligned
- breaking: require Python 3.11 or newer
- chore: ignore generated Tutor `config.yml` and `env/` artifacts from local test runs

## Version 20.0.0 (2026-03-17)

- Feat: Optimize Fluent Bit log file batching to reduce S3 file count
  - Updated `PANORAMA_LOGS_TOTAL_FILE_SIZE` default from `1M` to `50M`
  - Updated `PANORAMA_LOGS_UPLOAD_TIMEOUT` default from `15m` to `10m`
  - Added new `PANORAMA_LOGS_UPLOAD_CHUNK_SIZE` setting (default `10M`) to control multipart upload chunk size
  - These changes reduce the number of S3 files generated by approximately 50-100x, improving storage efficiency and reducing costs
- Feat: Use plugin slots to add Panorama to the learner dashboard MFE
- Chore: Add GitHub Actions for package validation on push and PyPI publishing on GitHub releases
- Upgrade Tutor compatibility to `20.x.x`
- Use `openedx-backend-version` `20.0.0`
- Update Panorama MFE to `open-release/teak/v202603170221`

## Version 19.1.3 (2026-03-04)

- Use openedx-backend-version 16.0.15 (fix user arn)

## Version 19.1.2 (2026-03-04)
- Use openedx-backend-version 16.0.14 (use default ARN if not specified for usesr in custom mode)
- Use frontend-app-learner-dashboard panorama/sumac/v20260304 (remove isActive from Panorama menu)

## Version 19.1.1 (2025-12-10)
- Update MFE version to open-release/sumac/v20251202. Fix author view in custom mode.

## Version 19.1.0 (2025-07-11)
- Fix: Add submissions tables to openedx_mysql datasource

## Version 19.0.0 (2025-04-23) (2025-04-22)
- Feat: Set K8s memory resources with PANORAMA_K8S_JOB_MEMORY_REQUEST and PANORAMA_K8S_JOB_MEMORY_LIMIT. 
  This replaces PANORAMA_K8S_JOB_MEMORY
- Fix: Improve MFE management. Prevent errors when commands are run out of the root directory.
- Chore: Update for Sumac

## Version 18.2.1 (2025-03-27)
- Feat: Add Panorama link to hamburger menu in learner dashboard

## Version 18.2.0 (2025-03-26)
- Fix: Remove PANORAMA_ADD_HEADER_LINK and replaced by PANORAMA_ADD_DASHBOARD_LINK.
Now the Panorama link is in the learner-dashboard MFE instead of a header.

## Version 18.1.4 (2025-02-19)
- Fix: use panorama-elt version 0.3.2 to fix a crash when a problem is empty.

## Version 18.1.3 (2024-10-22)
- Fix: Fix favicon in Panorama MFE.
- Refactor: Install header before nmp ci to improve compatibility with other plugins.
- Chore: Upgrade docker images

## Version 18.1.2 (2024-09-24)
- Feat: Add PANORAMA_K8S_JOB_MEMORY setting to configure the k8s job memory request

## Version 18.1.1 (2024-09-18)
- Fix: Fix bug in extract_and_load command
- Upgrade backend to 16.0.12

## Version 18.1.0 (2024-08-02)
- Fix: Fixed bug in k8s init job

## Version 18.0.1 (2024-07-29)
- Upgrade MFE to open-release/redwood.20240729

## Version 18.0.0 (2024-07-26)
- Upgrade to Redwood
## Version 17.0.1 (2024-07-29)
- Upgrade MFE to open-release/palm.20240701

## Version 17.0.0 (2024-07-26)
- Upgrade Docker base images
- Upgrade to Quince

## Version 16.3.1 (2024-06-24)
- Install backend from pypi

## Version 16.3.0 (2024-06-05)
- Panorama new experience: introducing DEMO, FREE, SAAS and CUSTOM modes
- Integration into Open edX via the Panorama MFE

## Version 16.2.3 (2024-05-03)
- Fix a bug causing an error when db password is all numeric

## Version 16.2.2 (2024-03-04)
- Upgraded panorama-elt to 0.3.1

## Version 16.2.1 (2024-02-19)
- Fixed plugin load priority

## Version 16.2.0 (2024-02-19)
- Fixed call to init task

## Version 16.1.0 (2023-12-19)
- Upgrade Fluentbit to 2.32.0

## Version 16.0.0 (2023-11-17)
- Upgrade to Palm

## Version 16.0.1 (2023-12-01)
- Fix wrong default raw logs bucket

## Version 14.1.1 (2023-10-06)
- Fix: Set weight field type as double

## Version 14.1.0 (2023-09-26)
- Add problem weight to course structures

## Version 14.0.2 (2023-09-04)
- Use panorama-elt 0.2.4. Fix bug with course re-runs

## Version 14.0.1 (2023-07-17)
- Add support for tracking logs in Tutor local installations
- Update versioning numbers to match Tutor versioning

## Version 0.4.10 (2023-07-17)
- Fix crontab in local docker image

## Version 0.4.9 (2023-06-24)
- Use panorama-elt 0.2.3. Fix bug that skipped the first course in the db

## Version 0.4.8 (2023-04-26)
- Use variables to set docker image names

## Version 0.4.2 (2023-04-17)
- Add enterprise_pendingenterprisecustomeruser

## Version 0.4.1 (2023-04-14)
- Add enterprise_enterprisecustomer and enterprise_enterprisecustomeruser tables

## Version 0.4.0 (2023-04-10)
- Add completion_blockcompletion table

## Version 0.3.1 (2023-02-15)
- Fix bug in push hooks that prevented panorama-elt-logs image to be pushed.

## Version 0.3.0 (2023-01-12)
- Added two settings to control when fluentbit uploads log files: PANORAMA_LOGS_TOTAL_FILE_SIZE (default 1M) and 
PANORAMA_LOGS_UPLOAD_TIMEOUT (default 15m). A new file will be uploaded when it exceeds the total file size,
or after the upload timeout, whatever happens first. Increase these values to reduce traffic (and cost)
when uploading to the datalake. Reduce them to have faster updates.

## 0.2.4
- Improved init command in K8s
- Added PANORAMA_DEBUG option (default=False) to have debug logs
- Added PANORAMA_RUN_K8S_FLUENTBIT option (default=True) to skip fluentbit manifests in K8s

## 0.2.1
- Add the option PANORAMA_USE_SPLIT_MONGO (default True)
## 0.1.9
- Fix: use PANORAMA_REGION in fluentbit configuration
- Improve fluentbit config
- Add student anonymous user id table
- Add site configuration table
- Add PANORAMA_FLB_LOG_LEVEL to set fluent-bit logging level (default: info). 
Set to 'debug' to debug fluentbit.
- Use the aws credentials configured for Panorama, for fluentbit
## 0.1.8
- Fixed a bug in panorama-elt
## 0.1.7
- Enable image building. 
- Create datalake tables and views in the init routine
- Improve readme.
## 0.0.1
- Initial release
