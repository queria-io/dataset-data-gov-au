# data.gov.au catalog

The catalog of [data.gov.au](https://data.gov.au/), the Australian Government's open data portal, as a Queria dataset (`data_gov_au`): every dataset, its files, tags and publishing organisation, as tables you can query with SQL.

## Tables

- `catalog.datasets`: one row per dataset (about 140,000), with its title, description, publisher, licence and dates
- `catalog.resources`: the files and links of each dataset, with format and URL
- `catalog.dataset_tags`: the tags of each dataset
- `catalog.organizations`: the publishing organisations

## How it works

1. `pipelines/ckan.py` pages through the whole catalog with the CKAN Action API (`package_search` and `organization_list`) and writes `data/catalog/*.ndjson`. It takes the portal URL as an argument and has nothing specific to data.gov.au
2. dbt builds `catalog.datasets`, `catalog.resources`, `catalog.dataset_tags` and `catalog.organizations` through raw → stg → mart in `models/catalog/`

Every run fetches the whole catalog again (`package_search` returns 500 datasets per page). There is no incremental fetch. If a page still times out after retries, the same offset is fetched again in pages of 250, then 125; if 125 also times out, the run stops.

The reader is a generalised copy of `pipelines/ckan.py` in dataset-metro-tokyo. It will move to dataset-shared when a second CKAN portal (Canada) is added.

## Run it

```bash
git clone https://github.com/queria-io/dataset-shared.git shared
uv sync
uv run --group dev pytest
uv run python -c "import main; main.fetch()"
uv run dbt build --profiles-dir ci   # build without publishing
scripts/build.sh                     # build and publish to Queria
```

When a change lands on main, the Apply workflow (`.github/workflows/sync.yml`) publishes the dataset to Queria. It also runs every week, on Monday at 03:17 Japan time (Sunday 18:17 UTC).

## Licence

The content of the data.gov.au site is provided under Creative Commons Attribution (latest version, CC BY 4.0) ([Disclaimer and Copyright](https://data.gov.au/node/25)). Each dataset's own data is under the licence its publisher chose, shown in `catalog.datasets.license_id`.

## Code license

The code in this repository is licensed under [MIT](LICENSE.md). The license does not cover the data. See the source notes for the terms that apply to the data.
