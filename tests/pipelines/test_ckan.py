import json
from urllib.parse import parse_qs, urlsplit

import pytest

from pipelines import ckan

PORTAL = "https://portal.example/data"


def portal(packages: list[dict], organizations: list[dict], page: int = 2, org_page: int = 2):
    """A CKAN portal that answers package_search and organization_list from the lists."""
    calls = []

    def get(url: str) -> bytes:
        calls.append(url)
        parts = urlsplit(url)
        assert parts.path.startswith("/data/api/3/action/")
        query = {k: v[0] for k, v in parse_qs(parts.query).items()}
        name = parts.path.rsplit("/", 1)[1]
        if name == "package_search":
            assert query["sort"] == "name asc"
            start = int(query["start"])
            result = {"count": len(packages), "results": packages[start:start + page]}
        elif name == "organization_list":
            offset = int(query["offset"])
            result = organizations[offset:offset + org_page]
        else:
            raise AssertionError(name)
        return json.dumps({"success": True, "result": result}).encode()

    return get, calls


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def test_download_catalog_pages_through_everything(tmp_path):
    packages = [{"id": str(i), "name": f"d{i}"} for i in range(5)]
    organizations = [{"id": f"o{i}", "name": f"org{i}"} for i in range(3)]
    get, calls = portal(packages, organizations)

    ckan.download_catalog(PORTAL, tmp_path, get=get, wait=0)

    assert read(tmp_path / "packages.ndjson") == packages
    assert read(tmp_path / "organizations.ndjson") == organizations
    # 5 datasets in pages of 2, then 3 organisations in pages of 2 and the empty page
    assert len(calls) == 3 + 3


def test_a_dataset_repeated_across_pages_is_written_once(tmp_path):
    packages = [{"id": "a"}, {"id": "b"}, {"id": "b"}, {"id": "c"}]
    get, _ = portal(packages, [{"name": "o"}])

    ckan.download_catalog(PORTAL, tmp_path, get=get, wait=0)

    assert [p["id"] for p in read(tmp_path / "packages.ndjson")] == ["a", "b", "c"]


def test_an_empty_answer_keeps_the_previous_file(tmp_path):
    (tmp_path / "packages.ndjson").write_text('{"id": "old"}\n')
    get, _ = portal([], [])

    with pytest.raises(RuntimeError):
        ckan.download_catalog(PORTAL, tmp_path, get=get, wait=0)

    assert read(tmp_path / "packages.ndjson") == [{"id": "old"}]


def test_an_api_error_is_raised():
    def get(url: str) -> bytes:
        return json.dumps({"success": False, "error": {"message": "nope"}}).encode()

    with pytest.raises(RuntimeError, match="package_search"):
        list(ckan.packages(PORTAL, get=get, wait=0))


def test_timeout_retries_same_position_with_smaller_pages():
    sizes = []

    def get(url):
        query = parse_qs(urlsplit(url).query)
        start, rows = int(query["start"][0]), int(query["rows"][0])
        sizes.append((start, rows))
        if start == 1 and rows > 125:
            raise TimeoutError
        return json.dumps({"success": True, "result": {"count": 3, "results": [{"id": start}]}}).encode()

    assert list(ckan.packages(PORTAL, get, wait=0)) == [{"id": i} for i in range(3)]
    assert sizes == [(0, 500), (1, 500), (1, 250), (1, 125), (2, 125)]


def test_persistent_timeout_keeps_previous_packages(tmp_path):
    path = tmp_path / "packages.ndjson"
    path.write_text("previous")
    calls = []

    def get(url):
        calls.append(url)
        raise TimeoutError

    with pytest.raises(TimeoutError):
        ckan.download_catalog(PORTAL, tmp_path, get=get, wait=0)
    assert len(calls) == 3
    assert path.read_text() == "previous"
