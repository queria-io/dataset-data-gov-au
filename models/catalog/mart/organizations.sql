-- データを提供する組織（連邦・州の省庁など）
select
    organization_code,
    title,
    description,
    dataset_count
from {{ ref('stg_organizations') }}
