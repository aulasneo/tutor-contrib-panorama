"""Local contract tests; run with Tutor 22 and tutor-mfe 22 installed."""
from pathlib import Path

import pytest
import yaml
from tutor import env
from tutorpanorama import plugin

ROOT = Path(__file__).resolve().parents[1] / "tutorpanorama"


def render(path, **overrides):
    values = {
        f"PANORAMA_{key}": value
        for section in ("defaults", "unique")
        for key, value in plugin.config[section].items()
    }
    values.update(K8S_NAMESPACE="school-a", LMS_HOST="courses.example.org", MFE_HOST="apps.courses.example.org", ENABLE_HTTPS=True,
                  PANORAMA_DOCKER_IMAGE="panorama:test", PANORAMA_LOGS_DOCKER_IMAGE="panorama-logs:test",
                  PANORAMA_AWS_ACCESS_KEY="test-key", PANORAMA_AWS_SECRET_ACCESS_KEY="test-secret")
    values.update(overrides)
    return env.Renderer(values).render_str((ROOT / path).read_text())


@pytest.mark.parametrize("mode", ["DEMO", "FREE", "SAAS", "CUSTOM"])
@pytest.mark.parametrize("enabled", [False, True])
@pytest.mark.parametrize("fluent", [False, True])
def test_mode_matrix(mode, enabled, fluent):
    values = dict(PANORAMA_MODE=mode, PANORAMA_MFE_ENABLED=enabled, PANORAMA_RUN_K8S_FLUENTBIT=fluent,
                  PANORAMA_K8S_JOB_MEMORY_REQUEST="256Mi", PANORAMA_K8S_JOB_MEMORY_LIMIT="512Mi")
    jobs = list(yaml.safe_load_all(render("patches/k8s-jobs", **values)))
    cron = next((job for job in jobs if job and job["kind"] == "CronJob"), None)
    init_job = next(job for job in jobs if job and job["kind"] == "Job")
    assert init_job["metadata"]["name"] == "panorama-job"
    assert "backoffLimit" not in init_job["spec"]
    assert "activeDeadlineSeconds" not in init_job["spec"]
    assert bool(cron) == (mode != "DEMO")
    if cron:
        assert cron["spec"]["concurrencyPolicy"] == "Forbid"
        assert cron["spec"]["schedule"] == plugin.config["unique"]["CRONTAB"]
        assert cron["spec"]["startingDeadlineSeconds"] == 300
        assert cron["spec"]["successfulJobsHistoryLimit"] == 1
        assert cron["spec"]["failedJobsHistoryLimit"] == 2
        assert cron["spec"]["jobTemplate"]["spec"]["backoffLimit"] == 1
        assert cron["spec"]["jobTemplate"]["spec"]["activeDeadlineSeconds"] == 3300
        container = cron["spec"]["jobTemplate"]["spec"]["template"]["spec"]["containers"][0]
        assert container["resources"] == {"requests": {"memory": "256Mi"}, "limits": {"memory": "512Mi"}}
    deploy = list(yaml.safe_load_all(render("patches/k8s-deployments", **values)))
    assert any(deploy) == (fluent and mode in ["SAAS", "CUSTOM"])
    compose = yaml.safe_load(render("patches/local-docker-compose-services", **values)) or {}
    assert ("panorama" in compose) == (mode != "DEMO")
    assert ("panorama_logs" in compose) == (mode in ["SAAS", "CUSTOM"])
    if "panorama_logs" in compose:
        assert compose["panorama_logs"]["volumes"] == [
            "../plugins/panorama/apps/panorama-elt/fluent-bit-local.conf:/fluent-bit/etc/fluent-bit.conf:ro",
            "../plugins/panorama/apps/panorama-elt/parsers.conf:/fluent-bit/etc/parsers.conf:ro",
            "../../data/lms:/openedx/data:ro",
            "../../data/panorama-fluentbit:/var/lib/panorama-fluentbit",
        ]
    for patch in ["mfe-lms-production-settings", "mfe-lms-development-settings", "mfe-env-config-buildtime-imports", "mfe-env-config-buildtime-definitions", "mfe-site-custom-app-imports", "mfe-site-custom-app-final", "openedx-dockerfile-post-python-requirements"]:
        assert bool(render(f"patches/{patch}", **values).strip()) == enabled
    init = render("templates/panorama/tasks/lms/init", **values)
    assert "makemigrations" not in init
    assert ("./manage.py lms migrate" in init) == (enabled and mode != "DEMO")
    if mode == "DEMO":
        assert "Panorama DEMO mode, skipping" in init


@pytest.mark.parametrize("mode,fluent,role,expected", [
    ("SAAS", True, "arn:aws:iam::123456789012:role/example", True),
    ("CUSTOM", True, "arn:aws:iam::123456789012:role/example", True),
    ("SAAS", False, "arn:aws:iam::123456789012:role/example", False),
    ("FREE", True, "arn:aws:iam::123456789012:role/example", False),
    ("SAAS", True, "", False),
])
def test_fluent_bit_pod_identity(mode, fluent, role, expected):
    docs = list(yaml.safe_load_all(render(
        "patches/k8s-deployments", PANORAMA_MODE=mode,
        PANORAMA_RUN_K8S_FLUENTBIT=fluent,
        K8S_EKS_POD_IDENTITY_ROLE_ARN=role, K8S_EKS_CLUSTER_NAME="cluster-a",
    )))
    associations = [doc for doc in docs if doc and doc.get("kind") == "PodIdentityAssociation"]
    assert bool(associations) == expected
    if expected:
        assert associations[0]["spec"] == {"clusterName": "cluster-a", "namespace": "school-a",
                                           "serviceAccount": "fluent-bit", "roleARN": role}


@pytest.mark.parametrize("cluster", ["", None])
def test_fluent_bit_pod_identity_requires_cluster(cluster):
    docs = yaml.safe_load_all(render(
        "patches/k8s-deployments", PANORAMA_MODE="SAAS", PANORAMA_RUN_K8S_FLUENTBIT=True,
        K8S_EKS_POD_IDENTITY_ROLE_ARN="arn:aws:iam::123456789012:role/example",
        K8S_EKS_CLUSTER_NAME=cluster,
    ))
    assert not any(doc and doc.get("kind") == "PodIdentityAssociation" for doc in docs)


def test_configurable_sources_and_disabled_navigation():
    from tutormfe import plugin as mfe_plugin
    original_config = plugin._loaded_config.copy()
    try:
        # Prime Tutor's caches with the old config, as config save/default rendering does.
        plugin._load_panorama_config({"PANORAMA_MFE_ENABLED": True})
        mfe_plugin.get_mfes()
        mfe_plugin.get_plugin_slots("all")
        mfe_plugin.get_frontend_slots()
        plugin._load_panorama_config({"PANORAMA_MFE_ENABLED": False})
        assert "panorama" not in mfe_plugin.get_mfes()
        assert not any("PanoramaSiteLink" in slot for slot in mfe_plugin.get_frontend_slots())
        assert "panorama" not in plugin._add_panorama_mfes({})
        assert plugin._panorama_legacy_slots([]) == []
        assert plugin._panorama_frontend_slots([]) == []
        plugin._load_panorama_config({"PANORAMA_MFE_ENABLED": True, "PANORAMA_MFE_REPO": "https://example.org/test.git", "PANORAMA_MFE_VERSION": "tested-sha", "PANORAMA_MFE_PORT": 2101})
        assert plugin._add_panorama_mfes({})["panorama"] == {"repository": "https://example.org/test.git", "version": "tested-sha", "port": 2101}
        assert len(plugin._panorama_frontend_slots([])) == 2
        for target, slot in zip(("secondaryLinks", "mobileMenuLinks"), plugin._panorama_frontend_slots([])):
            assert f"slotId: 'org.openedx.frontend.slot.header.{target}.v1'" in slot
            assert f"id: 'panorama_{target}', component: PanoramaSiteLink" in slot
            assert "widget:" not in slot
        assert any(
            slot_name == "org.openedx.frontend.layout.header_mobile_main_menu.v1"
            for _mfe_name, slot_name, _contents in plugin._panorama_legacy_slots([])
        )
    finally:
        plugin._load_panorama_config(original_config)


@pytest.mark.parametrize("memory_request,limit,expected", [
    (None, None, None),
    ("256Mi", None, {"requests": {"memory": "256Mi"}}),
    (None, "512Mi", {"limits": {"memory": "512Mi"}}),
    ("256Mi", "512Mi", {"requests": {"memory": "256Mi"}, "limits": {"memory": "512Mi"}}),
])
def test_job_memory_and_custom_cron_tuning(memory_request, limit, expected):
    jobs = list(yaml.safe_load_all(render(
        "patches/k8s-jobs", PANORAMA_MODE="CUSTOM",
        PANORAMA_K8S_JOB_MEMORY_REQUEST=memory_request, PANORAMA_K8S_JOB_MEMORY_LIMIT=limit,
        PANORAMA_CRONTAB="*/15 * * * *", PANORAMA_K8S_JOB_BACKOFF_LIMIT=3,
        PANORAMA_K8S_JOB_ACTIVE_DEADLINE_SECONDS=900,
        PANORAMA_K8S_CRON_STARTING_DEADLINE_SECONDS=60,
    )))
    init = next(job for job in jobs if job and job["kind"] == "Job")
    cron = next(job for job in jobs if job and job["kind"] == "CronJob")
    assert cron["spec"]["schedule"] == "*/15 * * * *"
    assert cron["spec"]["startingDeadlineSeconds"] == 60
    recurring = cron["spec"]["jobTemplate"]["spec"]
    assert recurring["backoffLimit"] == 3
    assert recurring["activeDeadlineSeconds"] == 900
    assert "backoffLimit" not in init["spec"]
    assert "activeDeadlineSeconds" not in init["spec"]
    for spec in (init["spec"], recurring):
        assert spec["template"]["spec"]["restartPolicy"] == "Never"
        container = spec["template"]["spec"]["containers"][0]
        assert container.get("resources") == expected


def test_urls_and_collector_state_isolation():
    assert 'https://apps.courses.example.org/panorama/' in render("patches/mfe-lms-production-settings")
    assert 'http://apps.courses.example.org/panorama/' in render("patches/mfe-lms-production-settings", ENABLE_HTTPS=False)
    assert ':2100/panorama/' in render("patches/mfe-lms-development-settings")
    config = render("templates/panorama/apps/panorama-elt/fluent-bit.conf")
    assert '/var/log/containers/lms*.log' in config
    assert 'multiline.parser  docker, cri' in config
    assert 'store_dir        /var/lib/panorama-fluentbit/s3' in config
    assert '/tracking_logs/$TAG[1]/' in config
    assert 'upload_chunk_size' not in config
    deployment = render("patches/k8s-deployments", PANORAMA_MODE="CUSTOM")
    assert 'panorama-school-a-pod-log-reader' in deployment
    assert '/var/lib/panorama-fluentbit/school-a' in deployment


def test_cluster_collector_matches_sites_and_excludes_workers():
    from fnmatch import fnmatchcase

    config = render("templates/panorama/apps/panorama-elt/fluent-bit.conf")
    options = dict(line.strip().split(None, 1) for line in config.splitlines()
                   if line.strip().startswith(("Path ", "Exclude_Path ")))

    def collects(filename):
        path = f"/var/log/containers/{filename}"
        return fnmatchcase(path, options["Path"]) and not fnmatchcase(path, options["Exclude_Path"])

    for namespace in ("school-a", "school-b", "third-site"):
        assert collects(f"lms-123-abc_{namespace}_lms-deadbeef.log")
        assert not collects(f"lms-worker-123-abc_{namespace}_lms-deadbeef.log")
        # The agreed cluster-wide input includes sidecars; changing it needs a cutover review.
        assert collects(f"lms-123-abc_{namespace}_sidecar-deadbeef.log")
        assert not collects(f"cms-123-abc_{namespace}_cms-deadbeef.log")
    assert '/tracking_logs/$TAG[1]/' in config


def test_kubernetes_metadata_buffer_is_bounded_and_configurable():
    path = "templates/panorama/apps/panorama-elt/fluent-bit.conf"
    assert "Buffer_Size      4M" in render(path)
    assert "Buffer_Size      8M" in render(path, PANORAMA_FLB_KUBE_BUFFER_SIZE="8M")


def test_panorama_bindings_are_namespaced():
    imports = render("patches/mfe-env-config-buildtime-imports")
    assert 'AppContext' not in imports
    assert 'useContext' not in imports
    assert 'as panorama' in imports
    definitions = render("patches/mfe-env-config-buildtime-definitions")
    assert 'panoramaUnsubscribe(subscription)' in definitions
    assert '/panorama/api/get-user-access' in definitions
    assert 'administrator' not in definitions
