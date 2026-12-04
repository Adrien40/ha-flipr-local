"""Consistency of the manifest, the quality scale declaration and the changelogs.

Home Assistant's hassfest does not check quality_scale.yaml for custom
integrations, so these checks keep the Platinum declaration honest.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
INTEGRATION = next((ROOT / "custom_components").iterdir())
MANIFEST = json.loads((INTEGRATION / "manifest.json").read_text(encoding="utf-8"))
RULES = yaml.safe_load((INTEGRATION / "quality_scale.yaml").read_text("utf-8"))["rules"]

HA_QUALITY_SCALE_RULES = frozenset(
    {
        # Bronze
        "action-setup",
        "appropriate-polling",
        "brands",
        "common-modules",
        "config-flow",
        "config-flow-test-coverage",
        "dependency-transparency",
        "docs-actions",
        "docs-conditions",
        "docs-high-level-description",
        "docs-installation-instructions",
        "docs-removal-instructions",
        "docs-triggers",
        "entity-event-setup",
        "entity-unique-id",
        "has-entity-name",
        "runtime-data",
        "test-before-configure",
        "test-before-setup",
        "unique-config-entry",
        # Silver
        "action-exceptions",
        "config-entry-unloading",
        "docs-configuration-parameters",
        "docs-installation-parameters",
        "entity-unavailable",
        "integration-owner",
        "log-when-unavailable",
        "parallel-updates",
        "reauthentication-flow",
        "test-coverage",
        # Gold
        "devices",
        "diagnostics",
        "discovery",
        "discovery-update-info",
        "docs-data-update",
        "docs-examples",
        "docs-known-limitations",
        "docs-supported-devices",
        "docs-supported-functions",
        "docs-troubleshooting",
        "docs-use-cases",
        "dynamic-devices",
        "entity-category",
        "entity-device-class",
        "entity-disabled-by-default",
        "entity-translations",
        "exception-translations",
        "icon-translations",
        "reconfiguration-flow",
        "repair-issues",
        "stale-devices",
        # Platinum
        "async-dependency",
        "inject-websession",
        "strict-typing",
    }
)


def test_manifest_keys_are_sorted_like_hassfest_expects():
    """domain, name, then alphabetical (script/util.py in Home Assistant core)."""
    fixed = {"domain": ".domain", "name": ".name"}
    keys = list(MANIFEST)
    assert keys == sorted(keys, key=lambda k: fixed.get(k, k))


def test_manifest_declares_the_platinum_tier():
    assert MANIFEST["quality_scale"] == "platinum"
    assert MANIFEST["codeowners"]  # required from Silver upwards


def test_every_quality_scale_rule_is_done_or_justified():
    for rule, value in RULES.items():
        status = value if isinstance(value, str) else value.get("status")
        assert status in ("done", "exempt"), f"{rule}: {status}"
        if status == "exempt":
            assert isinstance(value, dict) and value.get("comment"), (
                f"{rule}: an exemption needs a comment"
            )


def test_platinum_rules_are_present():
    assert set(RULES) == HA_QUALITY_SCALE_RULES


def test_quality_scale_matches_ci_and_brand_assets():
    tests_wf = (ROOT / ".github" / "workflows" / "tests.yaml").read_text(
        encoding="utf-8"
    )
    cov_match = re.search(r"--cov-fail-under=(\d+)", tests_wf)
    assert cov_match is not None and int(cov_match.group(1)) == 100

    mypy_wf = (ROOT / ".github" / "workflows" / "mypy.yaml").read_text(encoding="utf-8")
    assert "mypy --strict" in mypy_wf

    for filename in ("icon.png", "icon@2x.png", "logo.png", "logo@2x.png"):
        assert (INTEGRATION / "brand" / filename).is_file()


@pytest.mark.parametrize("readme", ["README.md", "README.fr.md"])
def test_readmes_include_removal_and_platinum_badge(readme):
    text = (ROOT / readme).read_text(encoding="utf-8")
    assert re.search(
        r"^#+ .*(removal|uninstall|suppression|d[ée]sinstall)",
        text,
        re.IGNORECASE | re.MULTILINE,
    )
    assert "HA%20Quality%20Scale-Platinum" in text


def test_versions_agree_across_manifest_and_both_changelogs():
    for name in ("CHANGELOG.md", "CHANGELOG.fr.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        first = re.search(r"^## \[?(\d+\.\d+\.\d+)\]?(?:\s|$)", text, re.MULTILINE)
        assert first and first.group(1) == MANIFEST["version"], name
