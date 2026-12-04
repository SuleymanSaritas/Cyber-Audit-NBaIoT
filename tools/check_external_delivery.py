"""Check generated scholarly text and populated dashboard against verified results."""
import json
from cyber_audit.common import ROOT,REPORTS,save_json
from cyber_audit.academic_writeup import strengthen_continuation
from streamlit.testing.v1 import AppTest
path=ROOT/'docs/PROPOSAL_CONTINUATION.md';text=path.read_text(encoding='utf-8')
assert strengthen_continuation(text)==text,'Academic section regeneration must be idempotent'
assert text.count('<!-- ACADEMIC_EXTERNAL_BEGIN -->')==1
assert 'independent-domain outcomes are currently unobserved' not in text
assert json.loads((REPORTS/'external_eval/verification.json').read_text())['records']==126
app=AppTest.from_file(str(ROOT/'src/cyber_audit/dashboard.py')).run(timeout=60)
assert not app.exception,[x.message for x in app.exception]
assert len(app.tabs)==8 and app.tabs[-1].label=='Bağımsız dış test'
save_json(REPORTS/'external_eval/delivery_checks.json',{'status':'passed','dashboard_tabs':8,'academic_regeneration_idempotent':True,'external_section_count':1})
print('EXTERNAL_DELIVERY_CHECK_PASSED')
