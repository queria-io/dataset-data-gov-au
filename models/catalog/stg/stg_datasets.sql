{# データセットのステージング。列名を揃え、日時を TIMESTAMP にする。公開中（state = active）のものだけ。 #}

select
    id as package_id,
    name as dataset_code,
    title,
    notes as description,
    json_extract_string(organization, '$.name') as organization_code,
    json_extract_string(organization, '$.title') as organization_title,
    license_id,
    license_title,
    license_url,
    maintainer,
    try_cast(num_resources as integer) as num_resources,
    try_cast(metadata_created as timestamp) as metadata_created,
    try_cast(metadata_modified as timestamp) as metadata_modified
from {{ ref('raw_packages') }}
where coalesce(state, 'active') = 'active'
