"""Align to frozen source contract before any model scoring; preserve all rows."""
import sys,json,bisect
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from cyber_audit.common import ROOT,WORKSPACE,REPORTS,save_json,digest
from check_external_feature_fixture import Extract115,packets,decode

def main():
    gate=json.loads((REPORTS/'external_data/feature_fixture_probe.json').read_text())['heldout_validation']
    assert gate['mismatched_values']==0 and gate['heldout_packets']==20000
    inv=json.loads((ROOT/'data/processed/complete.json').read_text());names=inv['features'];records=[]
    out=ROOT/'data/external_aligned';out.mkdir(exist_ok=True)
    for scenario in ['os_scan','fuzzing']:
        src=ROOT/'data/external/kitsune'/scenario;dest=out/('kitsune_'+scenario);dest.mkdir(exist_ok=True)
        meta=pd.read_parquet(src/'metadata.parquet');meta.to_parquet(dest/'metadata.parquet',index=False)
        writer=None
        for batch in pq.ParquetFile(src/'native_features.parquet').iter_batches(batch_size=50000):
            table=pa.Table.from_batches([batch]).rename_columns(names)
            if writer is None:writer=pq.ParquetWriter(dest/'features.parquet',table.schema,compression='zstd')
            writer.write_table(table)
        writer.close();records.append({'capture_id':dest.name,'rows':len(meta),'known':len(meta),'unknown':0,'source_type':'archived positional 115; reconstructed PCAP fixture validates semantics/order'})
        print('ALIGNED',dest.name,len(meta),flush=True)
    manifest=json.loads((WORKSPACE/'archive/external_datasets/iot23_v2/manifest.json').read_text())
    for capture in manifest['captures']:
        dest=out/('iot23_'+capture);dest.mkdir(exist_ok=True)
        src=ROOT/'data/external/iot23_v2'/capture
        meta=pd.read_parquet(src/'metadata.parquet');native=pd.read_parquet(src/'native_features.parquet')
        flows={}
        for i,row in meta.iterrows():
            proto=str(native.iloc[i]['proto']);a,b=str(row['id.orig_h']),str(row['id.resp_h'])
            sp,dp=(str(row['id.orig_p']),str(row['id.resp_p'])) if proto in ['tcp','udp'] else ('0','0')
            start=float(row['ts']);duration=native.iloc[i]['duration'];end=start+(0 if pd.isna(duration) else float(duration))
            key=(a,b,sp,dp,proto);value=(start,end,int(row.binary_target),i)
            flows.setdefault(key,[]).append(value)
            reverse=(b,a,dp,sp,proto)
            if reverse!=key:flows.setdefault(reverse,[]).append(value)
        for key in flows:flows[key].sort()
        starts={k:[r[0] for r in v] for k,v in flows.items()}
        raw=next((WORKSPACE/'archive/external_datasets/iot23_v2/raw'/capture).glob('*.pcap'))
        ext=Extract115();features=[];labels=[];timestamps=[];flowids=[];ambiguous=0;matched=0;count=0;writer=None
        with raw.open('rb') as f:
            for t,buf,size in packets(f):
                p=decode(t,buf,size);_,_,_,_,a,b,sp,dp,proto=p
                key=(a,b,sp if proto in ['tcp','udp'] else '0',dp if proto in ['tcp','udp'] else '0',proto)
                candidates=flows.get(key,[]);n=bisect.bisect_right(starts.get(key,[]),t+1e-6)
                matches=[r for r in candidates[:n] if t<=r[1]+1e-6]
                lab={r[2] for r in matches};label=next(iter(lab)) if len(lab)==1 else -1
                matched+=int(bool(matches));ambiguous+=int(len(matches)>1)
                features.append(ext.update(p));labels.append(label);timestamps.append(t);flowids.append(matches[0][3] if len(matches)==1 else -1);count+=1
                if len(features)==5000:
                    x=np.asarray(features);assert np.isfinite(x).all()
                    table=pa.table({name:x[:,j] for j,name in enumerate(names)})
                    if writer is None:writer=pq.ParquetWriter(dest/'features.parquet',table.schema,compression='zstd')
                    writer.write_table(table);features=[]
            if features:
                x=np.asarray(features);assert np.isfinite(x).all();table=pa.table({name:x[:,j] for j,name in enumerate(names)})
                if writer is None:writer=pq.ParquetWriter(dest/'features.parquet',table.schema,compression='zstd')
                writer.write_table(table)
        writer.close()
        md=pd.DataFrame({'source_row':np.arange(count),'binary_target':np.array(labels,dtype=np.int8),'timestamp':timestamps,'unique_flow_id':flowids});md.to_parquet(dest/'metadata.parquet',index=False)
        r={'capture_id':dest.name,'rows':count,'known':int((md.binary_target>=0).sum()),'unknown':int((md.binary_target<0).sum()),'labels':{str(k):int(v) for k,v in md.binary_target.value_counts().items()},'packet_flow_matched':matched,'multiple_flow_matches':ambiguous,'multiple_same_label_policy':'accept binary label only if all matching flows agree; unique flow id -1','capture_reset':True,'warmup_excluded':0,'raw_sha256':digest(raw)}
        records.append(r);save_json(dest/'alignment.json',r);print('ALIGNED',r,flush=True)
    save_json(REPORTS/'external_data/alignment_verification.json',{'status':'passed','features':names,'fixture':gate,'records':records,'no_target_model_scoring_during_alignment':True,'feature_code_sha256':digest(ROOT/'tools/check_external_feature_fixture.py'),'pinned_afterimage_sha256':digest(ROOT/'sources/extractor_history/AfterImage.py'),'limitations':['compatibility with archived measured feature definition, not a newly specified ideal extractor','Kitsune same extractor lineage','unknown labels preserved and excluded only from metrics','IoT packet labels derived from flow intervals; not manual packet-level ground truth']})
    print('ALIGNMENT_COMPLETE',flush=True)
if __name__=='__main__':main()
