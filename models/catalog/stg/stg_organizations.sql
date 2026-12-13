{# 提供組織のステージング。 #}

select
    name as organization_code,
    title,
    description,
    try_cast(package_count as integer) as dataset_count,
    try_cast(created as timestamp) as created
from {{ ref('raw_organizations') }}
where coalesce(state, 'active') = 'active'
