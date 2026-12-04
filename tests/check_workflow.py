"""Static source checks only. Run: python tests/check_workflow.py"""
import json,csv
from pathlib import Path
root=Path(__file__).resolve().parents[1]
w=json.loads((root/'workflows/pump_monitoring_public_demo.json').read_text(encoding='utf-8'))
assert not w.get('active',False)
ns={n['name']:n for n in w['nodes']}
assert len(ns)==16
assert ns['Schedule Trigger']['parameters']['rule']['interval'][0]['minutesInterval']==5
assigns=ns['Edit Fields']['parameters']['assignments']['assignments']
assert any(a['name']=='vibration_mm_s' and 'Math.random()' in str(a['value']) for a in assigns)
assert ns['Append row in sheet1']['parameters']['columns']['value']['timestamp']=='={{ $json.timestamp }}'
for name in ['Update State to HIGH','Update State to NORMAL']:
 c=ns[name]['parameters']['filters']['conditions'][0]
 assert c.get('keyName')=='id' and c.get('keyValue')=='={{ $json.id }}'
for n in w['nodes']:
 assert 'credentials' not in n
 if n['type']=='n8n-nodes-base.gmail':
  assert n['parameters']['sendTo']=='YOUR_EMAIL@example.com'
con=w['connections']
assert any(link['node']=='High Alert Email Notification' for links in con['Update State to HIGH']['main'] for link in links)
assert any(link['node']=='Send Recovery Notification' for links in con['Update State to NORMAL']['main'] for link in links)
rows=list(csv.DictReader((root/'data/pump_vibration_observations.csv').open(newline='',encoding='utf-8')))
assert len(rows)==43
assert sum(float(r['vibration_mm_s'])>float(r['limit_mm_s']) for r in rows)==21
print('Static checks passed; this does NOT execute n8n.')

# Separate, sanitized error workflow (static checks only).
e=json.loads((root/'workflows/pump_monitoring_error_handler_public_demo.json').read_text(encoding='utf-8'))
assert e['name']=='Pump Monitoring - Error Handler'
assert e['active'] is False
assert len(e['nodes'])==2
es={node['name']:node for node in e['nodes']}
assert es['Error Trigger']['type']=='n8n-nodes-base.errorTrigger'
assert es['Send a message']['type']=='n8n-nodes-base.gmail'
assert e['connections']['Error Trigger']['main'][0][0]['node']=='Send a message'
assert es['Send a message']['parameters']['emailType']=='text'
assert es['Send a message']['parameters']['sendTo']=='YOUR_EMAIL@example.com'
assert '$json.workflow.name' in es['Send a message']['parameters']['message']
assert '$json.execution?.error?.message' in es['Send a message']['parameters']['message']
assert all('credentials' not in node and 'webhookId' not in node for node in e['nodes'])
assert 'meta' not in e and 'id' not in e
print('Separate Error Handler static checks passed; no n8n runtime test performed.')

# Full ten-column log audit (static, offline).
full_rows=list(csv.DictReader((root/'data/pump_monitoring_full_log.csv').open(newline='',encoding='utf-8')))
expected_fields=['timestamp','equipment','vibration_mm_s','limit_mm_s','temperature_c','pressure_bar','priority','condition','recommended_action','alarm_active']
assert len(full_rows)==43
assert list(full_rows[0].keys())==expected_fields
assert all(all(row.get(field,'').strip() for field in expected_fields) for row in full_rows)
assert all((float(row['vibration_mm_s'])>float(row['limit_mm_s']))==(row['priority']=='HIGH') for row in full_rows)
assert all((row['priority']=='HIGH')==(row['alarm_active']=='TRUE') for row in full_rows)
assert set(row['temperature_c'] for row in full_rows)=={'76'}
assert set(row['pressure_bar'] for row in full_rows)=={'4.5'}
print('Complete monitoring log checks passed (43 rows, 10 fields, no classification mismatches).')
