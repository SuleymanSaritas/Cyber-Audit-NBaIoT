"""Create a local, importable Colab notebook without touching Google Drive."""
import json
from cyber_audit.common import ROOT,ARTIFACTS
manifest=json.loads((ARTIFACTS/'mixed_experiment_v1/transfer_manifest.json').read_text())
cells=[]
def cell(kind,source):
    item={'cell_type':kind,'id':'cell-'+str(len(cells)),'metadata':{},'source':source.splitlines(keepends=True)}
    if kind=='code':item.update(execution_count=None,outputs=[])
    cells.append(item)
cell('markdown','# Independent mixed-data experiment v1\n\nSeparate exploratory GPU training; original models remain frozen. Upload this notebook to Colab and optionally save a copy in Drive. This local notebook is not automatically saved to your Google account.\n\nInput: artifacts/mixed_experiment_v1/public_bundle.tar (public data and frozen reference copies). Two grouped scenarios, 18 new fits, 216 evaluation records. Test subsets up to 100k/capture. Prior external outcomes were already seen; this is not a new blind validation. Use a T4 GPU runtime. No credentials are embedded.\n')
cell('code',(ROOT/'tools/colab/setup_gpu.py').read_text(encoding='utf-8'))
cell('code',f'''from google.colab import files
from pathlib import Path
import hashlib,tarfile
uploaded=files.upload()  # Select public_bundle.tar from the separate experiment folder.
p=Path('/content/public_bundle.tar')
assert p.exists(), 'Upload public_bundle.tar'
with p.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()=={manifest['sha256']!r}
base=Path('/content/mixed_eval');base.mkdir(exist_ok=True)
with tarfile.open(p) as tar: tar.extractall(base,filter='data')
del uploaded
print('Input checksum verified')
''')
code='from pathlib import Path\nimport subprocess,os\n'
for relative,dest in [('tools/colab/gpu_runner.py','gpu_runner.py'),('tools/colab/mixed_gpu_runner.py','mixed_gpu_runner.py'),('config/gpu_profile_v2.json','gpu_profile.json')]:
    code+=f"Path('/content/{dest}').write_text({(ROOT/relative).read_text(encoding='utf-8')!r},encoding='utf-8')\n"
code+="env=os.environ.copy();env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')\nsubprocess.run(['/content/cyber_gpu_clean/bin/python','-u','/content/mixed_gpu_runner.py'],env=env,check=True)\n"
cell('code',code)
cell('code',"from google.colab import files\nimport json\nfrom pathlib import Path\nprint(Path('/content/mixed_eval/results/completion.json').read_text())\nfiles.download('/content/gpu_results.tar.gz')\n")
dest=ROOT/'notebooks/mixed_experiment_v1.ipynb';dest.parent.mkdir(exist_ok=True)
dest.write_text(json.dumps({'cells':cells,'metadata':{'colab':{'name':'mixed_experiment_v1.ipynb'},'accelerator':'GPU','kernelspec':{'name':'python3','display_name':'Python 3'}},'nbformat':4,'nbformat_minor':5},ensure_ascii=False,indent=1),encoding='utf-8')
for item in cells:
    if item['cell_type']=='code':compile(''.join(item['source']),str(dest),'exec')
print('MIXED_COLAB_NOTEBOOK_READY',str(dest))
