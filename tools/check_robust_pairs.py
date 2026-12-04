import numpy as np
from cyber_audit.common import ARTIFACTS,REPORTS,save_json
checked=0
for p in sorted((ARTIFACTS/'robustness').glob('*/device_*/seed_*/rf/evidence.npz')):
    with np.load(p) as rf,np.load(p.parent.parent/'lr/evidence.npz') as lr:
        for field in ['fit_device','fit_index','test_index','y','cal_device','cal_index']:
            assert np.array_equal(rf[field],lr[field]),(str(p),field)
    checked+=1
assert checked==156
save_json(REPORTS/'robustness/matched_supervised_verification.json',{'status':'passed','verified_lr_rf_pairs':checked,'checks':['matched fitting row identities','matched test rows and labels','matched calibration rows']})
print('MATCHED_SUPERVISED_PAIRS_PASSED',checked)
