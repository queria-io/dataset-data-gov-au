-- 全データセットの配布ファイル
select
    resource_id,
    package_id,
    name,
    description,
    format,
    url,
    mimetype,
    size_bytes,
    created,
    last_modified,
    resource_position
from {{ ref('stg_resources') }}
where resource_id is not null
