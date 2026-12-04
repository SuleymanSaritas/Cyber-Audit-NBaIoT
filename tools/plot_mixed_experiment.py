import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from cyber_audit.common import REPORTS
folder=REPORTS/'mixed_experiment_v1';assert json.loads((folder/'verification.json').read_text())['status']=='passed'
df=pd.read_csv(folder/'capture_means.csv');df=df[df.model=='rf']
names={'nbaiot_device1':'N-BaIoT device1','iot23_CTU-IoT-Malware-Capture-8-1':'IoT-23 Hakai','iot23_CTU-IoT-Malware-Capture-20-1':'IoT-23 Torii','iot23_CTU-IoT-Malware-Capture-34-1':'IoT-23 Mirai','kitsune_fuzzing':'Kitsune Fuzzing','kitsune_os_scan':'Kitsune OS Scan'}
fig,axes=plt.subplots(2,2,figsize=(11,8),sharex=True)
for row,scenario in enumerate(['A','B']):
    part=df[df.scenario==scenario];caps=[c for c in names if c in set(part.capture_id)]
    for col,key in enumerate(['fpr','recall']):
        ax=axes[row,col]
        for j,(condition,policy,label,color) in enumerate([('reference','original_source','Original frozen model','#555555'),('mixed','source_only','Mixed, source threshold','#1766aa'),('mixed','pooled_benign','Mixed, pooled threshold','#c05025')]):
            p=part[(part.condition==condition)&(part.calibration_policy==policy)].set_index('capture_id').reindex(caps)
            ax.plot(100*p[key],np.arange(len(caps))+(j-1)*.18,'o',color=color,label=label,markersize=6)
        ax.set_yticks(np.arange(len(caps)),[names[c] for c in caps]);ax.invert_yaxis();ax.set_xlim(-3,103);ax.set_xticks([0,25,50,75,100]);ax.grid(axis='x',alpha=.25)
        ax.set_title(f'Scenario {scenario}: '+('benign false-positive rate' if key=='fpr' else 'attack recall'))
        if col:ax.tick_params(labelleft=False)
        if row:ax.set_xlabel('Percent (three-seed mean)')
handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.54,.945),ncol=3,frameon=False,fontsize=8)
fig.suptitle('Independent mixed-data GPU pilot — Random Forest',fontsize=14)
fig.text(.5,.025,'25k total fitting rows per model; up to100k uniform test rows per capture. Known labels only.\nOne source fold; exploratory after earlier external results; source calibration sizes differ from frozen reference.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.075,1,.915));fig.savefig(folder/'mixed_rf_operating_points.png',dpi=170)
print('MIXED_RF_FIGURE_READY')
