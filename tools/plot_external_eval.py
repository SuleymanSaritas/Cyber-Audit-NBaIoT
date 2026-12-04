"""Static scientific summary from independently verified external metrics."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from cyber_audit.common import REPORTS
folder=REPORTS/'external_eval'
assert json.loads((folder/'verification.json').read_text())['status']=='passed'
df=pd.read_csv(folder/'capture_means.csv')
names={'iot23_CTU-Honeypot-Capture-4-1':'IoT-23 Hue (benign)',
       'iot23_CTU-Honeypot-Capture-5-1':'IoT-23 Echo (benign)',
       'iot23_CTU-IoT-Malware-Capture-8-1':'IoT-23 Hakai',
       'iot23_CTU-IoT-Malware-Capture-20-1':'IoT-23 Torii',
       'iot23_CTU-IoT-Malware-Capture-34-1':'IoT-23 Mirai',
       'kitsune_fuzzing':'Kitsune Fuzzing','kitsune_os_scan':'Kitsune OS Scan'}
fig,axes=plt.subplots(2,2,figsize=(12,9),sharex=True)
for row,backend in enumerate(['cpu','gpu']):
    for col,(metric,title) in enumerate([('fpr','Benign false-positive rate'),('recall','Attack recall')]):
        ax=axes[row,col]
        for j,(kind,color) in enumerate([('lr','#1766aa'),('rf','#c05025'),('if','#648b36')]):
            s=df[(df.backend==backend)&(df.model==kind)].set_index('capture_id').reindex(names)
            ax.plot(100*s[metric].to_numpy(),np.arange(7)+(j-1)*.15,'o',color=color,label=kind.upper(),markersize=5)
        ax.set_title(f'{backend.upper()} — {title}');ax.set_xlim(-3,103);ax.set_xticks([0,25,50,75,100]);ax.grid(axis='x',alpha=.25)
        ax.set_yticks(np.arange(7),[names[k] for k in names]);ax.invert_yaxis()
        if col:ax.tick_params(labelleft=False)
        if row:ax.set_xlabel('Percent (three-seed mean)')
handles,labels=axes[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.55,.945),ncol=3,frameon=False)
fig.suptitle('Frozen-source models on external captures',fontsize=15)
fig.text(.5,.025,'Known-label subset only; Torii 45.89%, Mirai 68.77% coverage. Benign-only recall is undefined.\nOne source fold; different frozen sklearn/cuML models; no target threshold tuning.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.07,1,.93))
fig.savefig(folder/'external_operating_points.png',dpi=170)
print('EXTERNAL_PLOT_READY')
