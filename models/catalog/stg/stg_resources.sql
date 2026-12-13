{# 配布ファイル（リソース）のステージング。resources の JSON 配列を 1 行 = 1 ファイルに展開する。 #}

with exploded as (
    select
        id as package_id,
        unnest(from_json(resources, '[{
            "id": "VARCHAR",
            "name": "VARCHAR",
            "description": "VARCHAR",
            "format": "VARCHAR",
            "url": "VARCHAR",
            "mimetype": "VARCHAR",
            "size": "VARCHAR",
            "created": "VARCHAR",
            "last_modified": "VARCHAR",
            "position": "VARCHAR"
        }]')) as r
    from {{ ref('raw_packages') }}
    where coalesce(state, 'active') = 'active'
)

select
    r.id as resource_id,
    package_id,
    r.name,
    r.description,
    upper(nullif(trim(r.format), '')) as format,
    r.url,
    r.mimetype,
    try_cast(r.size as bigint) as size_bytes,
    try_cast(r.created as timestamp) as created,
    try_cast(r.last_modified as timestamp) as last_modified,
    try_cast(r."position" as integer) as resource_position
from exploded
