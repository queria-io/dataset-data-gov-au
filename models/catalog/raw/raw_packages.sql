{# CKAN API package_search の生データ（1 行 = 1 データセット）。
   pipelines/ckan.py が data/catalog/packages.ndjson に保存する。
   入れ子（organization / resources / tags）は JSON のまま持ち、展開と型変換は stg で行う。
   data.gov.au の検索結果には、同じ name（URL の末尾）で id が違う行が 100 件余り混ざる。
   CKAN の name は 1 つしかないはずなので、更新日時が新しい方だけを残す。 #}

select *
from read_json(
    'data/catalog/packages.ndjson',
    format='newline_delimited',
    -- 資料を数千件持つデータセットは 1 行が 16MB（既定の上限）を超える
    maximum_object_size=268435456,
    columns={
        'id': 'VARCHAR',
        'name': 'VARCHAR',
        'title': 'VARCHAR',
        'notes': 'VARCHAR',
        'license_id': 'VARCHAR',
        'license_title': 'VARCHAR',
        'license_url': 'VARCHAR',
        'maintainer': 'VARCHAR',
        'metadata_created': 'VARCHAR',
        'metadata_modified': 'VARCHAR',
        'num_resources': 'VARCHAR',
        'state': 'VARCHAR',
        'type': 'VARCHAR',
        'organization': 'JSON',
        'resources': 'JSON',
        'tags': 'JSON'
    }
)
qualify row_number() over (partition by name order by metadata_modified desc, id) = 1
