"""Standalone scientific figures for the general report, using verified CSVs only."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from cyber_audit.common import REPORTS
out=REPORTS/'research_delivery';out.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
teal='#176B75';rust='#BA583D';gray='#43566A'
def save(fig,name):fig.tight_layout();fig.savefig(out/name,dpi=170,bbox_inches='tight');plt.close(fig)
c=pd.read_csv(REPORTS/'core_summary.csv').set_index('model').reindex(['lr','rf','if'])
for suffix,titles in [('', ['Saldırı yakalama oranı','Yanlış alarm oranı']),('_en', ['Attack recall','Benign false-positive rate'])]:
    fig,ax=plt.subplots(1,2,figsize=(10,3.2))
    for a,key,title,col in zip(ax,['recall','fpr'],titles,[teal,rust]):
        values=100*c[key].to_numpy();a.bar(['LR','RF','IF'],values,color=col,width=.55);a.set_title(title);a.set_ylim(0,110 if key=='recall' else 6);a.set_ylabel('%')
        for i,v in enumerate(values):a.text(i,v+(.8 if key=='recall' else .08),f'{v:.2f}'.replace('.',',') if suffix=='' else f'{v:.2f}',ha='center',fontsize=10)
    save(fig,'core_metrics'+suffix+'.png')
e=pd.read_csv(REPORTS/'external_eval/capture_means.csv');e=e[e.model=='rf'];caps=['iot23_CTU-Honeypot-Capture-4-1','iot23_CTU-Honeypot-Capture-5-1','iot23_CTU-IoT-Malware-Capture-8-1','iot23_CTU-IoT-Malware-Capture-34-1','kitsune_fuzzing','kitsune_os_scan'];labels=['Hue','Echo','Hakai','Mirai','Fuzzing','OS Scan']
fig,ax=plt.subplots(figsize=(10,3.2));x=np.arange(len(caps))
for j,(backend,color) in enumerate([('cpu',gray),('gpu',teal)]):
    vals=100*e[e.backend==backend].set_index('capture_id').reindex(caps).fpr.to_numpy();ax.bar(x+(j-.5)*.33,vals,.32,label=backend.upper(),color=color)
ax.set_xticks(x,labels);ax.set_ylim(0,110);ax.set_ylabel('Yanlış alarm %');ax.legend(ncol=2,loc='upper left',bbox_to_anchor=(0,1.2));ax.grid(axis='y',alpha=.15)
save(fig,'external_rf_fpr.png')
a=pd.read_csv(REPORTS/'threshold_adaptation/descriptive_macro.csv');a=a[(a.model=='rf')&a.calibration_capture.str.endswith('5-1')]
fig,axes=plt.subplots(1,2,figsize=(10,3.4))
for ax,backend in zip(axes,['cpu','gpu']):
    r=a[a.backend==backend].iloc[0];x=np.arange(2)
    ax.bar(x-.17,[100*r.baseline_recall,100*r.baseline_fpr],.33,color=gray,label='Önce');ax.bar(x+.17,[100*r.adapted_recall,100*r.adapted_fpr],.33,color=teal,label='Yeni eşik')
    ax.set_xticks(x,['Saldırı yakalama','Yanlış alarm']);ax.set_ylim(0,100);ax.set_title('RF '+backend.upper());ax.set_ylabel('%');ax.legend(frameon=False,fontsize=9)
save(fig,'adaptation_rf.png')
print('RESEARCH_FIGURES_READY')
