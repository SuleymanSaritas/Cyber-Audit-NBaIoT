"""Read-only audit of retained core evidence; never fit or deserialize models.

This is not a replacement for saved-Parquet score reconstruction or clean refitting.
Run with --source pointing at the complete original project directory.
"""
from pathlib import Path
import argparse, csv, hashlib, json
from datetime import datetime, timezone
from collections import defaultdict
import numpy as np

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(8*1024*1024),b''): h.update(block)
    return h.hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); p=args.source.resolve()
    cfg=json.loads((p/'config/protocol_v1.json').read_text(encoding='utf8'))
    inv=json.loads((p/'reports/data_inventory.json').read_text(encoding='utf8'))
    cfg_sha=digest(p/'config/protocol_v1.json'); inv_sha=digest(p/'reports/data_inventory.json')
    assert cfg['dataset_inventory_sha256']==inv_sha
    assert len(inv['features'])==115 and len(set(inv['features']))==115
    assert sum(x['rows'] for x in inv['sources'])==inv['total_rows']==7062606
    paths=sorted((p/'artifacts/core').glob('device_*/seed_*/*/result.json'))
    expected={(d,s,m) for d in cfg['device_order'] for s in cfg['seeds'] for m in ['lr','rf','if']}
    actual=set(); records=[]; models=[]; pair_samples={}; maxdiff=0.0
    labels={d:np.load(p/f'data/processed/{d}/y.npy',mmap_mode='r') for d in cfg['device_order']}
    for path in paths:
        r=json.loads(path.read_text(encoding='utf8')); folder=path.parent
        d,s,m=r['device_id'],r['seed'],r['model']; key=(d,s,m)
        assert key not in actual; actual.add(key)
        assert r['config_sha256']==cfg_sha and r['inventory_sha256']==inv_sha
        model_sha=digest(folder/'model.joblib'); assert model_sha==r['model_sha256']
        assert r['status']=='complete' and r['n']==len(labels[d])
        assert r['benign']==int(np.count_nonzero(labels[d]==0))
        assert r['attack']==int(np.count_nonzero(labels[d]==1))
        assert r['tp']+r['fn']==r['attack'] and r['fp']+r['tn']==r['benign']
        assert r['n']==r['tp']+r['fn']+r['fp']+r['tn']
        computed={'recall':r['tp']/r['attack'],'fpr':r['fp']/r['benign'],
                  'precision':r['tp']/(r['tp']+r['fp']) if r['tp']+r['fp'] else None,
                  'f1':2*r['tp']/(2*r['tp']+r['fp']+r['fn'])}
        for k,v in computed.items():
            if v is None:
                assert r[k] is None,(key,k)
                continue
            diff=abs(v-r[k]); maxdiff=max(maxdiff,diff); assert diff<1e-12,(key,k,diff)
        fitting=set(r['fitting_devices']); cal=r['calibration_device']
        assert len(fitting)==7 and d not in fitting and cal not in fitting and d!=cal
        order=cfg['device_order']; assert cal==order[(order.index(d)+1)%len(order)]
        with np.load(folder/'fit_sample.npz',allow_pickle=False) as z:
            device,index,y=z['device'],z['index'],z['y']
            assert len(index)==r['fitting_rows']<=cfg['supervised_budget']
            assert set(np.unique(device))<=fitting
            assert len(set(zip(device.tolist(),index.tolist())))==len(index)
            for did in np.unique(device):
                mask=device==did; assert np.array_equal(labels[int(did)][index[mask]],y[mask])
            if m=='if': assert np.all(y==0)
            else:
                signature=hashlib.sha256(device.tobytes()+index.tobytes()+y.tobytes()).hexdigest()
                if (d,s) in pair_samples: assert pair_samples[(d,s)]==signature
                else: pair_samples[(d,s)]=signature
        with np.load(folder/'calibration.npz',allow_pickle=False) as z:
            assert len(z['index'])==r['calibration_rows']
            assert np.all(labels[cal][z['index']]==0)
            th=float(np.quantile(z['score'],.99,method='higher'))
            assert abs(th-r['threshold'])<1e-12
            assert abs(float(np.mean(z['score']>th))-r['calibration_fpr'])<1e-12
        records.append(r); models.append({'path':str((folder/'model.joblib').relative_to(p)).replace('\\','/'),'sha256':model_sha})
    assert actual==expected,(expected-actual,actual-expected)
    summary=list(csv.DictReader((p/'reports/core_summary.csv').open(encoding='utf8',newline='')))
    for row in summary:
        for metric in ['ap','roc_auc','pr_auc','recall','precision','f1','fpr']:
            device_means=[np.mean([r[metric] for r in records if r['model']==row['model'] and r['device_id']==d and r[metric] is not None]) for d in cfg['device_order']]
            assert abs(float(np.mean(device_means))-float(row[metric]))<1e-12,(row['model'],metric)
    result={'status':'passed','created_utc':datetime.now(timezone.utc).isoformat(),
            'verified_core_records':len(records),'verified_model_checksums':len(models),
            'matched_supervised_pairs':len(pair_samples),'maximum_confusion_metric_difference':maxdiff,
            'checks':['config and inventory hashes','81 complete device/seed/model conditions',
                      'model bytes match recorded SHA256','recorded confusion arithmetic',
                      'device and seed macro aggregation','7/1/1 device roles',
                      'matched LR/RF source samples','sample labels match retained arrays',
                      'IF training is benign-only','higher quantile and strict threshold calibration'],
            'not_performed':['Parquet prediction-score reconstruction','model deserialization or inference',
                             'new fitting','clean-environment reproduction','full engineering benchmark'],
            'original_data_and_models_modified':False,'models':models}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps({k:v for k,v in result.items() if k!='models'}))

if __name__=='__main__':main()
