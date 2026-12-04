"""Stage native external tables with provenance, without claiming semantic N-BaIoT compatibility."""
import hashlib,json,struct,zipfile,sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,WORKSPACE,REPORTS,save_json,digest
RAW=WORKSPACE/'archive/external_datasets'
OUT=ROOT/'data/external'

def pcap_info(path):
    with path.open('rb') as f:
        h=f.read(24);magic=h[:4]
        endian={b'\xd4\xc3\xb2\xa1':'<',b'\xa1\xb2\xc3\xd4':'>',b'\x4d\x3c\xb2\xa1':'<',b'\xa1\xb2\x3c\x4d':'>'}[magic]
        snap,link=struct.unpack(endian+'II',h[16:]);count=0;last=None;backwards=0
        while r:=f.read(16):
            assert len(r)==16
            sec,sub,n,original=struct.unpack(endian+'IIII',r)
            assert n<=original and n<=snap
            stamp=(sec,sub)
            if last and stamp<last: backwards+=1
            last=stamp;f.seek(n,1);count+=1
        assert f.tell()==path.stat().st_size
    return {'packets':count,'snaplen':snap,'linktype':link,'backwards_timestamps':backwards,'framing':'passed'}

def stage_iot():
    m=json.loads((RAW/'iot23_v2/manifest.json').read_text());records=[]
    for capture in m['captures']:
        folder=RAW/'iot23_v2/raw'/capture
        label=next(folder.glob('*.labeled'));rows=[];fields=None
        with label.open(encoding='utf-8') as f:
            for line in f:
                if line.startswith('#fields'):fields=line.split()[1:]
                elif not line.startswith('#') and line.strip():
                    values=line.split();assert len(values)==len(fields),(capture,len(values),len(fields));rows.append(values)
        frame=pd.DataFrame(rows,columns=fields);n=len(frame)
        mapping=frame['label'].str.lower().map({'benign':0,'malicious':1}).fillna(-1).astype('int8')
        meta=frame[[c for c in ['ts','uid','id.orig_h','id.orig_p','id.resp_h','id.resp_p','label','detailed-label'] if c in frame]].copy()
        meta.insert(0,'source_row',np.arange(n,dtype=np.int64));meta.insert(0,'capture_id',capture);meta['binary_target']=mapping
        numeric=[c for c in ['duration','orig_bytes','resp_bytes','missed_bytes','orig_pkts','orig_ip_bytes','resp_pkts','resp_ip_bytes'] if c in frame]
        cat=[c for c in ['proto','service','conn_state','history','local_orig','local_resp'] if c in frame]
        features=frame[numeric+cat].copy()
        for c in numeric:features[c]=pd.to_numeric(features[c].replace('-',np.nan),errors='raise')
        dest=OUT/'iot23_v2'/capture;dest.mkdir(parents=True,exist_ok=True)
        features.to_parquet(dest/'native_features.parquet',index=False);meta.to_parquet(dest/'metadata.parquet',index=False)
        pc=next(folder.glob('*.pcap'));info=pcap_info(pc)
        record={'capture_id':capture,'flow_rows':n,'labels':{str(k):int(v) for k,v in mapping.value_counts().items()},'numeric_features':numeric,'categorical_features':cat,'pcap':info,'annotation_sha256':digest(label),'pcap_sha256':digest(pc),'missing_numeric_values':int(features[numeric].isna().sum().sum())}
        save_json(dest/'inventory.json',record);records.append(record)
        print('IOT_NATIVE_STAGED',capture,n,info['packets'],flush=True)
    save_json(OUT/'iot23_v2/schema_contract.json',{'status':'native_tables_staged_not_model_ready','records':records,'source_manifest_sha256':digest(RAW/'iot23_v2/manifest.json'),'native_flow_features_are_not_nbaiot_115':True,'label_mapping':{'benign':0,'malicious':1,'unknown':-1},'required_gate':'pinned compatible 115-feature extractor, bidirectional tuple/time packet-label join, ambiguous-match accounting, source-only preprocessing, no target fitting or threshold tuning'})

def stage_kitsune():
    manifest=json.loads((RAW/'kitsune/manifest.json').read_text());records=[]
    for scenario,prefix in [('os_scan','OS_Scan'),('fuzzing','Fuzzing')]:
        folder=RAW/'kitsune/raw'/scenario;dest=OUT/'kitsune'/scenario;dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(folder/f'{prefix}_labels.csv.zip') as z:
            labels=pd.read_csv(z.open(z.namelist()[0]))
        assert labels.shape[1]==2 and set(labels.iloc[:,1].unique())<={0,1}
        source_id=labels.iloc[:,0].to_numpy();assert np.array_equal(source_id,np.arange(1,len(labels)+1)) or np.array_equal(source_id,np.arange(len(labels)))
        target=labels.iloc[:,1].to_numpy(dtype=np.int8);count=0;invalid=0;writer=None
        try:
            with zipfile.ZipFile(folder/f'{prefix}_dataset.csv.zip') as z:
                for chunk in pd.read_csv(z.open(z.namelist()[0]),header=None,chunksize=50000,dtype=np.float64):
                    assert chunk.shape[1]==115
                    invalid+=int((~np.isfinite(chunk.to_numpy())).sum())
                    chunk.columns=[f'feature_{i:03d}' for i in range(115)]
                    table=pa.Table.from_pandas(chunk,preserve_index=False)
                    if writer is None:writer=pq.ParquetWriter(dest/'native_features.parquet',table.schema,compression='zstd')
                    writer.write_table(table);count+=len(chunk)
                    if count%500000==0:print('KITSUNE_ROWS',scenario,count,flush=True)
        finally:
            if writer:writer.close()
        assert count==len(target)
        pd.DataFrame({'capture_id':scenario,'source_row':np.arange(count,dtype=np.int64),'original_label_row_id':source_id,'binary_target':target}).to_parquet(dest/'metadata.parquet',index=False)
        r={'capture_id':scenario,'rows':count,'features':115,'nonfinite_values':invalid,'benign':int((target==0).sum()),'attack':int((target==1).sum()),'source_label_index_base':int(source_id[0]),'positional_feature_names':True,'semantic_mapping_to_source_verified':False}
        save_json(dest/'inventory.json',r);records.append(r);print('KITSUNE_NATIVE_STAGED',scenario,count,flush=True)
    save_json(OUT/'kitsune/schema_contract.json',{'status':'native_115_tables_staged_semantic_gate_pending','records':records,'source_manifest_sha256':digest(RAW/'kitsune/manifest.json'),'predictors':[f'feature_{i:03d}' for i in range(115)],'required_gate':'independently establish feature order/units/statistic definition; 115-column count is insufficient; overlap audit against original source; no score-based mapping selection'})

if __name__=='__main__':
    choice=sys.argv[1] if len(sys.argv)>1 else 'all'
    if choice in ['all','iot']:stage_iot()
    if choice in ['all','kitsune']:stage_kitsune()
