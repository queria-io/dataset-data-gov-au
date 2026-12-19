"""CKAN ポータルのカタログ（データセット・組織）を NDJSON に書く読み手。

dataset-metro-tokyo の pipelines/ckan.py を、ポータルの URL を引数に取る形にしたもの。
国やポータルに固有のことは書かない。2 つ目の CKAN ポータル（カナダ）を読むときに
dataset-shared にまとめる前提で、ここでは Queria の共通部品（shared/fetch.py）だけに頼る。

- package_search を最大 500 件ずつ全件ページングする。並びは name で固定し、
  取得中に更新があってもページの境目で行が動きにくくする。同じ id は 1 度だけ書く
- organization_list(all_fields) を offset でページングする。1 回に返る件数は
  CKAN の設定（group_and_organization_list_all_fields_max、既定 25）で頭打ちになる
- 毎回全件を取り直して上書きする（洗い替え）。途中で失敗したら前回のファイルを残す
"""

import json
import logging
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlencode

from shared.fetch import fetch, replacing

logger = logging.getLogger("pipelines")

USER_AGENT = "queria-build (+https://queria.io)"
PAGE_SIZE = 500
MIN_PAGE_SIZE = 125
# リクエストの間に空ける秒数
REQUEST_INTERVAL = 0.5

Get = Callable[[str], bytes]


def _fetch(url: str) -> bytes:
    return fetch(url, user_agent=USER_AGENT)


def action(portal: str, name: str, params: dict, get: Get = _fetch):
    """CKAN の Action API を呼んで result を返す。"""
    body = json.loads(get(f"{portal.rstrip('/')}/api/3/action/{name}?{urlencode(params)}"))
    if not body.get("success"):
        raise RuntimeError(f"CKAN API error: {name}: {body.get('error')}")
    return body["result"]


def packages(portal: str, get: Get = _fetch, wait: float = REQUEST_INTERVAL) -> Iterator[dict]:
    """全データセットを 1 件ずつ返す。"""
    seen: set[str] = set()
    start = 0
    rows = PAGE_SIZE
    while True:
        try:
            result = action(portal, "package_search", {"rows": rows, "start": start, "sort": "name asc"}, get)
        except TimeoutError:
            # 通信の再試行を使い切ったページは、先頭位置を変えずに応答を小さくする。
            if rows <= MIN_PAGE_SIZE:
                raise
            rows = max(MIN_PAGE_SIZE, rows // 2)
            logger.warning("package_search: timeout at start=%d, reducing rows to %d", start, rows)
            time.sleep(wait)
            continue
        for package in result["results"]:
            if package["id"] not in seen:
                seen.add(package["id"])
                yield package
        start += len(result["results"])
        if not result["results"] or start >= result["count"]:
            break
        time.sleep(wait)
    if len(seen) < result["count"]:
        logger.warning("  package_search: %d of %d datasets", len(seen), result["count"])


def organizations(portal: str, get: Get = _fetch, wait: float = REQUEST_INTERVAL) -> Iterator[dict]:
    """全組織を 1 件ずつ返す。"""
    offset = 0
    while True:
        items = action(portal, "organization_list", {"all_fields": "true", "offset": offset}, get)
        if not items:
            return
        yield from items
        offset += len(items)
        time.sleep(wait)


def _write(path: Path, rows: Iterator[dict]) -> int:
    count = 0
    with replacing(path) as tmp, tmp.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            count += 1
        if count == 0:
            raise RuntimeError(f"no rows for {path.name}")
    return count


def download_catalog(portal: str, dest: Path, get: Get = _fetch, wait: float = REQUEST_INTERVAL) -> None:
    """portal（例 https://data.gov.au/data）のカタログを dest に書く。

    dest/packages.ndjson（1 行 = 1 データセット）と dest/organizations.ndjson（1 行 = 1 組織）。
    """
    dest.mkdir(parents=True, exist_ok=True)
    count = _write(dest / "packages.ndjson", packages(portal, get, wait))
    logger.info("  packages.ndjson: %d datasets", count)
    count = _write(dest / "organizations.ndjson", organizations(portal, get, wait))
    logger.info("  organizations.ndjson: %d organizations", count)
