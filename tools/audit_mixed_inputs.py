"""Independently recover row identities and enforce full-capture role separation."""
import json
import numpy as np
import pandas as pd
from cyber_audit.common import ROOT,ARTIFACTS,REPORTS,CACHE,save_json
base=ARTIFACTS/'mixed_experiment_v1';cfg=json.loads((ROOT/'config/mixed_experiment_v1.json').read_text())
hashes={p.name[:-9]:np.load(p,mmap_mode='r') for p in (base/'local').glob('*_hash.npy') if p.name.startswith(('iot23_','kitsune_'))}
for i in range(1,10):hashes['nbaiot_device'+str(i)]=np.load(CACHE/str(i)/'hash.npy',mmap_mode='r')
def matches(h,ref):
    ix=np.searchsorted(ref,h);valid=ix<len(ref);return bool(np.any(ref[ix[valid]]==h[valid]))
def recover(meta):
    h=np.empty(len(meta),dtype='V32')
    for origin,part in meta.groupby('origin'):
        ix=part['index'].to_numpy();h[part.index]=hashes[origin][ix]
        if origin.startswith('nbaiot_device'):y=np.load(CACHE/origin[13:]/'y.npy',mmap_mode='r')[ix]
        else:y=pd.read_parquet(ROOT/'data/external_aligned'/origin/'metadata.parquet',columns=['binary_target']).binary_target.to_numpy()[ix]
        assert np.array_equal(y,part.y.to_numpy()),origin
    return h
checks=[]
for scenario,spec in cfg['scenarios'].items():
    tests=np.unique(np.concatenate([hashes['nbaiot_device1']]+[hashes[c] for c in spec['test']]))
    blocked=np.unique(np.concatenate([tests,hashes['nbaiot_device2'],hashes[spec['calibration']]]))
    for which in ['source','external']:
        meta=pd.read_parquet(base/'input'/scenario/f'cal_{which}_meta.parquet');h=recover(meta)
        assert (meta.y==0).all() and not matches(h,tests)
    for seed in cfg['seeds']:
        for group in ['supervised','benign']:
            meta=pd.read_parquet(base/'input'/scenario/f'seed_{seed}'/(group+'_meta.parquet'));h=recover(meta)
            assert np.array_equal(h,np.load(base/'local'/f'{scenario}_{seed}_{group}_hash.npy'))
            assert not matches(h,blocked)
            checks.append({'scenario':scenario,'seed':seed,'group':group,'rows':len(h),'full_fit_cal_test_exact_overlap':0})
for cap in ['nbaiot_device1',*sorted(k for k in hashes if not k.startswith('nbaiot'))]:
    meta=pd.read_parquet(base/'input/tests'/(cap+'_meta.parquet'));recover(meta)
    ix=np.sort(np.random.default_rng(2701).choice(len(hashes[cap]),min(100000,len(hashes[cap])),replace=False))
    assert np.array_equal(meta['index'].to_numpy(),ix)
save_json(REPORTS/'mixed_experiment_v1/input_independent_checks.json',{'status':'passed','training_groups':checks,'calibration_disjoint_from_full_tests':True,'original_row_labels_equal':True,'uniform_test_samples_reconstructed':True})
print('MIXED_INPUT_INDEPENDENT_CHECKS_PASSED')
