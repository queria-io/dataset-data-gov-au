# dataset-data-gov-au

オーストラリア政府のオープンデータポータル [data.gov.au](https://data.gov.au/) のカタログ（全データセット・配布ファイル・タグ・提供組織）を Queria のデータセット `data_gov_au` にする。

## 仕組み

1. `pipelines/ckan.py` が CKAN の Action API（`package_search` と `organization_list`）を全件ページングして `data/catalog/*.ndjson` に書く。ポータルの URL を引数に取り、data.gov.au に固有のことは書かない
2. dbt が `models/catalog/` の raw → stg → mart で `catalog.datasets`・`catalog.resources`・`catalog.dataset_tags`・`catalog.organizations` を作る

毎回全件を取り直す（package_search は 500 件ずつ）。通信の再試行後もタイムアウトした場合、同じ位置から 250 件、125 件と取得単位を下げる。125 件でも時間切れなら処理を止める。

読み手は dataset-metro-tokyo の `pipelines/ckan.py` を写して一般化したもの。2 つ目の CKAN ポータル（カナダ）を読むときに dataset-shared にまとめる。

## 動かす

```bash
git clone https://github.com/queria-io/dataset-shared.git shared
uv sync
uv run --group dev pytest
uv run python -c "import main; main.fetch()"
uv run dbt build --profiles-dir ci   # 公開しないビルド
scripts/build.sh                     # ビルドして Queria に公開する
```

main に入ると GitHub Actions の Apply（`.github/workflows/sync.yml`）が Queria に公開する。定期実行は毎週月曜。

## ライセンス

data.gov.au のサイト上の内容は Creative Commons Attribution（最新版、CC BY 4.0）で提供されている（[Disclaimer and Copyright](https://data.gov.au/node/25)）。各データセットのデータ自体のライセンスは `catalog.datasets.license_id` に出版元が付けたもの。
