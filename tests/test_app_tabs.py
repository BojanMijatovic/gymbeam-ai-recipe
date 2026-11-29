"""The app's tabs (D59): projects, the brand-fit check, a new project's brief, the competitor benchmark, the docs.
All offline: the brand-fit check reads the delivered run's saved pages."""

from __future__ import annotations

import pytest
import yaml
from fastapi.testclient import TestClient

from recipe.api import competitors, docs, projects
from recipe.api.app import create_app
from recipe.replay import ReplayWeb
from recipe.settings import REPO_ROOT

DELIVERED = REPO_ROOT / "runs" / "20261128-2123_gymbeam-hr"


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(create_app(), base_url="http://127.0.0.1")


def test_the_projects_tab_lists_the_brand_with_its_variants_competitors_evidence_and_runs(client):
    gymbeam = next(p for p in client.get("/api/projects").json() if p["slug"] == "gymbeam-hr")
    assert gymbeam["name"] == "GymBeam Hrvatska" and gymbeam["variants"] == ["brief.yaml", "brief_benchmark.yaml"]
    assert [c["handle"] for c in gymbeam["competitors"]] == ["polleosport.hr"]
    assert gymbeam["evidence"]["posts"] == 15 and gymbeam["evidence"]["posts_yaml"]
    assert "20261128-2123_gymbeam-hr" in {r["id"] for r in gymbeam["runs"]}


def test_the_start_screen_knows_whether_a_project_has_instagram_evidence(client, tmp_path, monkeypatch):
    """Before a real run the app names a project without evidence: the engine would go on, its feed findings UNAVAILABLE."""
    from recipe.api import app as app_module

    gymbeam = {b["slug"]: b for b in client.get("/api/brands").json()}["gymbeam-hr"]["evidence"]
    assert gymbeam["posts"] == 15 and gymbeam["posts_yaml"] and gymbeam["screenshots"] >= 15
    (tmp_path / "novi-brend" / "instagram").mkdir(parents=True)
    (tmp_path / "novi-brend" / "brief.yaml").write_text("brand_name: Novi brend\n", encoding="utf-8")
    monkeypatch.setattr(app_module, "INPUTS", tmp_path)
    assert client.get("/api/brands").json()[0]["evidence"] == {"screenshots": 0, "posts": 0, "posts_yaml": False}


def test_a_new_project_is_validated_like_the_brief_and_never_overwritten(tmp_path, monkeypatch):
    monkeypatch.setattr(projects, "INPUTS", tmp_path)
    with pytest.raises(projects.ProjectError, match="Mapa projekta"):
        projects.create_project({"slug": "Novi Brend"})
    with pytest.raises(projects.ProjectError, match="nije valjan"):
        projects.create_project({"slug": "novi-brend", "brand_name": "Novi", "website_url": "https://novi.hr/"})
    form = {"slug": "novi-brend", "brand_name": "Novi brend", "instagram_handle": "@novibrend",
            "website_url": "https://novi.hr/", "products": "https://novi.hr/proizvod-1.html\nhttps://novi.hr/proizvod-2.html",
            "goals": ["saves", "comments"], "formats": ["carousel", "reel"], "must_avoid": "cijene, akcije"}
    projects.create_project(form)
    brief = yaml.safe_load((tmp_path / "novi-brend" / "brief.yaml").read_text(encoding="utf-8"))
    assert brief["instagram_handle"] == "novibrend" and len(brief["products"]) == 2
    assert brief["must_avoid"] == ["cijene", "akcije"] and (tmp_path / "novi-brend" / "instagram").is_dir()
    with pytest.raises(projects.ProjectError, match="već postoji"):
        projects.create_project(form)


class _SavedPages:
    """The delivered run's saved pages, as the brand-fit check's fetcher (no network)."""

    def __init__(self):
        self.web = ReplayWeb(DELIVERED)

    def allowed(self, url):
        return True

    def get(self, url):
        return self.web.get(url)

    def close(self):
        pass


def test_the_brand_fit_check_reads_schema_org_product_data_and_the_language():
    brief = yaml.safe_load((REPO_ROOT / "inputs" / "gymbeam-hr" / "brief.yaml").read_text(encoding="utf-8"))
    result = projects.brand_fit(brief["website_url"], brief["products"][0], _SavedPages())
    by_id = {c["id"]: c for c in result["checks"]}
    assert result["ok"] and by_id["schema"]["passed"] and by_id["language"]["passed"]
    assert "Kreatin" in (result["product_name"] or "")


def test_the_competitor_tab_compares_the_brand_with_its_competitor_from_the_benchmark_run():
    b = competitors.benchmark(REPO_ROOT / "runs")
    assert b is not None and b["run"] == "20261128-1940_gymbeam-hr"
    assert (b["brand"]["posts"], b["competitors"][0]["posts"]) == (15, 7)
    assert (b["brand"]["vi_posts"], b["competitors"][0]["ti_posts"]) == (9, 2)
    assert [f["id"] for f in b["findings"]] == ["A-024", "A-025", "A-026"]
    assert all(p["differs"] for p in b["plan"])


def test_the_delivery_schedule_is_read_from_its_calendar_file_in_croatian_time():
    """The calendar is not empty: three slots at 18:00 from the day after delivery, published 3, 2, 1 (D48)."""
    from recipe.api.views import schedule

    slots = schedule(DELIVERED)
    assert [s["post"] for s in slots] == ["P3", "P2", "P1"]
    assert all(s["start"].endswith("T18:00:00+01:00") for s in slots)
    assert slots[0]["title"].startswith("Objava 3 (reel)") and any(n.startswith("Glazba:") for n in slots[0]["notes"])


def test_the_api_answers_only_requests_to_this_machine_and_finds_no_odd_paths(client):
    """DNS rebinding: a page whose domain points at 127.0.0.1 names its own host, and is refused. A null byte in a
    file path or a newline after a run ID is not found, not a server error."""
    assert TestClient(create_app(), base_url="http://attacker.example").get("/api/health").status_code == 400
    assert client.get("/api/runs/20261128-2123_gymbeam-hr/files/..%00/x").status_code == 404
    assert client.get("/api/runs/20261128-2123_gymbeam-hr%0A").status_code == 404
    assert client.get("/api/runs/20261128-2123_gymbeam-hr/posts").json()["handle"] == "gymbeamhr"


def test_the_health_answer_names_the_api_version_the_ui_expects(client):
    assert client.get("/api/health").json()["api_version"] == 4


def test_the_docs_tab_renders_the_app_docs_and_serves_nothing_else(client):
    names = [d["name"] for d in client.get("/api/documents").json()]
    assert names[0] == "README"
    page = client.get("/api/documents/README").json()
    assert "<h1>" in page["html"] and 'src="/api/document-assets/app_post.jpg"' in page["html"]
    assert 'href="https://github.com/BojanMijatovic/gymbeam-ai-recipe/blob/main/docs/15_web_app.md"' in page["html"]
    assert client.get("/api/document-assets/app_post.jpg").status_code == 200
    assert client.get("/api/documents/..%2F08_decisions").status_code == 404
    assert client.get("/api/document-assets/..%2F..%2Fpyproject.toml").status_code == 404
    assert docs.listing() == client.get("/api/documents").json()
