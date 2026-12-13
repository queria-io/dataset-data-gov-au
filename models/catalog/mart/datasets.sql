-- data.gov.au の全データセット
select
    package_id,
    dataset_code,
    title,
    description,
    organization_code,
    organization_title,
    license_id,
    license_title,
    license_url,
    maintainer,
    num_resources,
    metadata_created,
    metadata_modified,
    '{{ var("portal") }}/dataset/' || dataset_code as portal_url
from {{ ref('stg_datasets') }}
