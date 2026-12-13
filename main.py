"""data.gov.au（オーストラリア政府のオープンデータポータル）のカタログのデータパイプライン。

1. ckan: CKAN API からデータセットと組織を取得して data/catalog/ に書く
2. dbt: dbt ビルド
"""

import logging
from pathlib import Path

from dbt.cli.main import dbtRunner

from pipelines import ckan

logging.basicConfig(level=logging.INFO, format="%(message)s")

# CKAN のルート。dbt_project.yml の vars.portal と同じ値にする
PORTAL = "https://data.gov.au/data"


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch():
    ckan.download_catalog(PORTAL, Path("data/catalog"))


def main():
    fetch()
    dbt_build()


if __name__ == "__main__":
    main()
