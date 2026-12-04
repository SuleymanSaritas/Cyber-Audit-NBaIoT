"""Build a separate bounded mixed-training pilot, never write old artifacts."""
import json,tarfile
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,REPORTS,ARTIFACTS,CACHE,save_json,digest,stamp
from cyber_audit.prepare import vector_hashes
from cyber_audit.experiment import Dataset

NAME='mixed_experiment_v1';out=ARTIFACTS/NAME;rep=REPORTS/NAME
out.mkdir(exist_ok=True);rep.mkdir(exist_ok=True)
cfg=json.loads((ROOT/'config'/f'{NAME}.json').read_text());names=json.loads((CACHE/'complete.json').read_text())['features']
protected=rep/'protection_before.json'
if not protected.exists():
    entries=[]
    for folder in ['core','gpu_extension','robustness','external_cpu','external_cpu_v2','external_gpu','threshold_adaptation']:
        for p in sorted((ARTIFACTS/folder).rglob('*')):
            if p.is_file():entries.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':digest(p)})
    save_json(protected,{'created_utc':stamp(),'files':entries});print('OLD_ARTIFACTS_PROTECTED',len(entries),flush=True)
data=out/'input';data.mkdir(exist_ok=True);local=out/'local';local.mkdir(exist_ok=True)
ds=Dataset();external={};hashes={}
for folder in sorted((ROOT/'data/external_aligned').iterdir()):
    hp=local/(folder.name+'_hash.npy')
    if not hp.exists():
        values=[]
        for b in pq.ParquetFile(folder/'features.parquet').iter_batches(batch_size=50000):values.append(vector_hashes(b.to_pandas().to_numpy()))
        np.save(hp,np.concatenate(values))
    hashes[folder.name]=np.load(hp,mmap_mode='r');external[folder.name]=pd.read_parquet(folder/'metadata.parquet')
    print('MIXED_HASHED',folder.name,len(hashes[folder.name]),flush=True)
def matches(h,ref):
    ix=np.searchsorted(ref,h);keep=ix<len(ref);result=np.zeros(len(h),dtype=bool);result[keep]=ref[ix[keep]]==h[keep];return result
def write(stem,x,y,origin,index):
    p=data/(stem+'.parquet');p.parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(x.astype('float32'),columns=names).to_parquet(p,index=False,compression='zstd')
    pd.DataFrame({'y':y,'origin':origin,'index':index}).to_parquet(data/(stem+'_meta.parquet'),index=False)
def ext_x(cap,ix):return pd.read_parquet(ROOT/'data/external_aligned'/cap/'features.parquet').iloc[ix].to_numpy()
def sample(pools,budget,seed):
    rng=np.random.default_rng(seed);quotas=np.zeros(len(pools),dtype=int);remain=budget
    while remain:
        active=[i for i,p in enumerate(pools) if len(p[1])>quotas[i]]
        assert active,'Insufficient nonoverlapping labelled data'
        per=max(1,remain//len(active))
        for i in active:
            n=min(per,len(pools[i][1])-quotas[i],remain);quotas[i]+=n;remain-=n
    selected=[]
    for q,(cap,ix) in zip(quotas,pools):
        chosen=np.sort(rng.choice(ix,q,replace=False));selected.append((cap,chosen))
    return selected
N1=np.asarray(ds.arrays[1]['presence']);n1hash=np.load(CACHE/'1/hash.npy',mmap_mode='r');n2hash=np.load(CACHE/'2/hash.npy',mmap_mode='r')
test_ix=np.sort(np.random.default_rng(2701).choice(len(N1),min(100000,len(N1)),replace=False))
write('tests/nbaiot_device1',ds.arrays[1]['X'][test_ix],ds.arrays[1]['y'][test_ix],np.full(len(test_ix),'nbaiot_device1'),test_ix)
for cap,md in external.items():
    ix=np.sort(np.random.default_rng(2701).choice(len(md),min(100000,len(md)),replace=False))
    write('tests/'+cap,ext_x(cap,ix),md.binary_target.to_numpy()[ix],np.full(len(ix),cap),ix)
audits=[]
for scenario,spec in cfg['scenarios'].items():
    assert set(spec['fit']).isdisjoint([spec['calibration'],*spec['test']])
    test_block=np.unique(np.concatenate([n1hash]+[hashes[c] for c in spec['test']]))
    fit_block=np.unique(np.concatenate([test_block,n2hash,hashes[spec['calibration']]]))
    cal=spec['calibration'];cy=external[cal].binary_target.to_numpy()
    cal_ix=np.flatnonzero((cy==0)&~matches(hashes[cal],test_block))
    nc=ds.eligible(2,[1],0);nc=nc[~matches(n2hash[nc],test_block)]
    n=min(10000,len(cal_ix),len(nc));assert n>=1000
    ex=np.sort(np.random.default_rng(2701).choice(cal_ix,n,replace=False));ni=np.sort(np.random.default_rng(2701).choice(nc,n,replace=False))
    write(scenario+'/cal_external',ext_x(cal,ex),np.zeros(n,dtype=int),np.full(n,cal),ex)
    write(scenario+'/cal_source',ds.arrays[2]['X'][ni],np.zeros(n,dtype=int),np.full(n,'nbaiot_device2'),ni)
    audit={'scenario':scenario,'calibration_rows_each':n,'calibration_test_overlap':0,'fits':[]}
    for seed in cfg['seeds']:
        for group,benign in [('supervised',False),('benign',True)]:
            source=ds.sample(list(range(3,10)),[1,2],8334,seed,benign_only=benign)
            xx=[source['X']];yy=[source['y']];oo=[np.array(['nbaiot_device'+str(i) for i in source['device']])];ii=[source['index']]
            excluded={}
            for family in ['iot23','kitsune']:
                pools=[]
                for cap in spec['fit']:
                    if not cap.startswith(family):continue
                    y=external[cap].binary_target.to_numpy();allowed=(y>=0)&~matches(hashes[cap],fit_block)
                    excluded[cap]=int(np.sum((y>=0)&~allowed))
                    for label in ([0] if benign else [0,1]):
                        ix=np.flatnonzero(allowed&(y==label))
                        if len(ix):pools.append((cap,ix))
                # Class equalization across the family, then equal capture allocation within each class.
                selected=[]
                for label,budget in ([(0,8333)] if benign else [(0,4167),(1,4166)]):
                    lp=[(c,ix) for c,ix in pools if external[c].binary_target.iloc[ix[0]]==label]
                    selected.extend(sample(lp,budget,seed))
                for cap,ix in selected:
                    xx.append(ext_x(cap,ix));yy.append(external[cap].binary_target.to_numpy()[ix]);oo.append(np.full(len(ix),cap));ii.append(ix)
            x=np.concatenate(xx);y=np.concatenate(yy);origin=np.concatenate(oo);ix=np.concatenate(ii)
            assert len(x)==25000 and (not benign or np.all(y==0))
            h=vector_hashes(x);assert not matches(h,fit_block).any()
            stem=f'{scenario}/seed_{seed}/{group}'
            write(stem,x,y,origin,ix);np.save(local/(scenario+'_'+str(seed)+'_'+group+'_hash.npy'),h)
            audit['fits'].append({'seed':seed,'group':group,'rows':25000,'family_rows':{f:int(sum(str(o).startswith(f) for o in origin)) for f in ['nbaiot','iot23','kitsune']},'excluded_exact_fit_matches':excluded,'fit_cal_test_exact_overlap':0})
            print('MIXED_SAMPLE',scenario,seed,group,flush=True)
    audits.append(audit)
for seed in cfg['seeds']:
    for kind in cfg['models']:
        src=ARTIFACTS/'gpu_extension/budget_25000/device_1'/f'seed_{seed}'/kind
        dest=data/'reference'/f'seed_{seed}'/kind;dest.mkdir(parents=True,exist_ok=True)
        import shutil
        for name in ['gpu_model.pkl','result.json']:shutil.copy2(src/name,dest/name)
shutil.copy2(ROOT/'config'/f'{NAME}.json',data/'profile.json')
save_json(rep/'split_verification.json',{'status':'passed','audits':audits,'test_sampling':'uniform fixed2701 unstratified, up to100k all labels incl unknown, same across models/seeds','feature_order':names,'test_rows_removed_for_hash_hygiene':0})
with tarfile.open(out/'public_bundle.tar','w') as tar:tar.add(data,arcname='input')
save_json(out/'transfer_manifest.json',{'sha256':digest(out/'public_bundle.tar'),'bytes':(out/'public_bundle.tar').stat().st_size,'profile_sha256':digest(ROOT/'config'/f'{NAME}.json')})
print('MIXED_BUNDLE_READY',(out/'public_bundle.tar').stat().st_size,flush=True)
