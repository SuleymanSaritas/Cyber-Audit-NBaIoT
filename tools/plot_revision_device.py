from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parents[1];d=pd.read_csv(P/'reports/core_device_means.csv');d=d[d.model=='rf']
fig,ax=plt.subplots(figsize=(8,3.7));ax.scatter(100*d.fpr,100*d.recall,s=52,color='#176b75')
for r in d.itertuples():ax.annotate(str(r.device_id),(100*r.fpr,100*r.recall),xytext=(5,-8 if int(r.device_id)%2 else 6),textcoords='offset points',fontsize=9)
ax.axvline(1,color='#ba583d',linestyle='--',linewidth=1,label='Source calibration target 1%')
ax.set(xlabel='Benign false-positive rate (%)',ylabel='Attack recall (%)',xlim=(-.2,11),ylim=(99.5,100.05))
ax.spines[['top','right']].set_visible(False);ax.grid(alpha=.15);ax.legend(loc='lower left',fontsize=9);fig.tight_layout()
fig.savefig(P/'deliverables/2026-10-29/.build/revision/device_tradeoff.png',dpi=190);plt.close(fig)
