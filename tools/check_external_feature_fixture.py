import sys,struct,socket,json,zipfile
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sources/extractor_history'))
# Compatibility alias only; numerical functions unchanged.
np.Inf=np.inf
import AfterImage as af
import dpkt

def packets(stream,ng=False):
    if ng:
        while head:=stream.read(8):
            typ,size=struct.unpack('<II',head);body=stream.read(size-12);assert len(stream.read(4))==4
            if typ==6:
                _,hi,lo,cap,orig=struct.unpack('<IIIII',body[:20]);yield ((hi<<32)+lo)/1e6,body[20:20+cap],orig
    else:
        header=stream.read(24);end='<' if header[:4]==b'\xd4\xc3\xb2\xa1' else '>'
        while h:=stream.read(16):
            sec,usec,cap,orig=struct.unpack(end+'IIII',h);yield sec+usec/1e6,stream.read(cap),orig

def decode(t,buf,length):
    eth=dpkt.ethernet.Ethernet(buf);mac=lambda b:':'.join(f'{c:02x}' for c in b)
    sm,dm=mac(eth.src),mac(eth.dst);src,dst=sm,dm;sp=dp='';proto='other'
    ip=eth.data
    if isinstance(ip,(dpkt.ip.IP,dpkt.ip6.IP6)):
        family=socket.AF_INET if isinstance(ip,dpkt.ip.IP) else socket.AF_INET6
        src,dst=socket.inet_ntop(family,ip.src),socket.inet_ntop(family,ip.dst)
        proto={6:'tcp',17:'udp',1:'icmp',58:'icmp'}.get(ip.p if family==socket.AF_INET else ip.nxt,'other')
        if proto in ['tcp','udp'] and hasattr(ip.data,'sport'):sp,dp=str(ip.data.sport),str(ip.data.dport)
        elif proto=='icmp':sp=dp='icmp'
    elif isinstance(ip,dpkt.arp.ARP):src,dst=socket.inet_ntoa(ip.spa),socket.inet_ntoa(ip.tpa);sp=dp='arp';proto='arp'
    return t,length,sm,dm,src,dst,sp,dp,proto

class Extract115:
    def __init__(self):self.db=[af.incStatDB(limit=1000000) for _ in range(5)]
    def update(self,p):
        t,size,sm,dm,src,dst,sp,dp,proto=p;groups=[[],[],[],[],[]]
        for lam in [5,3,1,.1,.01]:
            groups[0].extend(self.db[0].update_get_1D_Stats(sm+src,t,size,lam))
            groups[1].extend(self.db[1].update_get_1D_Stats(src,t,size,lam))
            keya,keyb=src+'|'+dst,dst+'|'+src
            hh=self.db[2].update_get_1D2D_Stats(keya,keyb,t,size,lam)
            hh=[hh[0],hh[1],np.sqrt(hh[2]),hh[4],hh[3],hh[5],hh[6]]
            groups[2].extend(hh)
            if src+dst+'_'+str(lam) not in self.db[3].HT:self.db[3].register(src+dst,lam,init_time=0,isTypeDiff=True)
            groups[3].extend(self.db[3].update_get_1D_Stats(src+dst,t,0,lam,isTypeDiff=True))
            a,b=(sm,dm) if sp=='arp' else (src+sp+'|'+dst+dp,dst+dp+'|'+src+sp)
            hp=self.db[4].update_get_1D2D_Stats(a,b,t,size,lam)
            hp=[hp[0],hp[1],np.sqrt(hp[2]),hp[4],hp[3],hp[5],hp[6]]
            groups[4].extend(hp)
        return np.array(sum(groups,[]))

if __name__=='__main__':
    reference=pq.ParquetFile(ROOT/'data/external/kitsune/os_scan/native_features.parquet').read_row_group(0).to_pandas().to_numpy()[:21000]
    archive=ROOT.parents[1]/'archive/external_datasets/kitsune/raw/os_scan/OS_Scan_pcap.pcapng.zip'
    result={}
    for use_orig in [True]:
        ext=Extract115();values=[]
        with zipfile.ZipFile(archive) as z:
            with z.open(z.namelist()[0]) as f:
                for t,b,n in packets(f,True):
                    values.append(ext.update(decode(t,b,n if use_orig else len(b))))
                    if len(values)==len(reference):break
        values=np.array(values);errors=[]
        held=~np.isclose(values[1000:],reference[1000:],rtol=1e-5,atol=1e-5)
        result['heldout_validation']={'development_packets':1000,'heldout_packets':len(reference)-1000,'mismatched_values':int(held.sum()),'rtol':1e-5,'atol':1e-5,'all_features':115}
        for start,end in [(0,15),(15,30),(30,65),(65,80),(80,115)]:
            errors.append({'columns':[start,end],'max_abs':float(np.max(np.abs(values[:,start:end]-reference[:,start:end]))),'close_fraction':float(np.isclose(values[:,start:end],reference[:,start:end],rtol=1e-5,atol=1e-6).mean())})
        result[str(use_orig)]=errors
    out=ROOT/'reports/external_data/feature_fixture_probe.json';out.write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2));assert not held.any(), 'Semantic fixture gate failed'
