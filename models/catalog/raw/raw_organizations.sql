{# CKAN API organization_list(all_fields) の生データ（1 行 = 1 組織）。
   pipelines/ckan.py が data/catalog/organizations.ndjson に保存する。 #}

select *
from read_json(
    'data/catalog/organizations.ndjson',
    format='newline_delimited',
    -- 資料を数千件持つデータセットは 1 行が 16MB（既定の上限）を超える
    maximum_object_size=268435456,
    columns={
        'id': 'VARCHAR',
        'name': 'VARCHAR',
        'title': 'VARCHAR',
        'description': 'VARCHAR',
        'package_count': 'VARCHAR',
        'created': 'VARCHAR',
        'state': 'VARCHAR'
    }
)
