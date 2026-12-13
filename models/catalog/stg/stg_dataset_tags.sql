{# データセットとタグの対応。tags の JSON 配列を 1 行 = 1 タグに展開する。 #}

select distinct
    id as package_id,
    unnest(from_json(tags, '[{"name": "VARCHAR"}]')).name as tag
from {{ ref('raw_packages') }}
where coalesce(state, 'active') = 'active'
