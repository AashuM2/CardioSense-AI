import sys,json,io,hashlib,compileall,warnings
from pathlib import Path
import numpy as np,pandas as pd,joblib
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).parent/'backend'))
from digitize import image_from_bytes,reconstruct
A=Path(__file__).parent/'backend/artifacts'; out={}
def check(name,fn):
 try: out[name]={'status':'PASS','result':fn()}
 except Exception as e: out[name]={'status':'FAIL','error':repr(e)}
def modelcheck():
 m=joblib.load(A/'ecg_arrhythmia_model.pkl'); cols=json.loads((A/'feature_schema.json').read_text())['feature_order']; samples=json.loads((A/'api_test_samples.json').read_text())
 for s in samples:
  x=pd.DataFrame([s['features']])[cols]; assert 'NSVF'[int(m.predict(x)[0])]==s['expected_prediction']; np.testing.assert_allclose(m.predict_proba(x)[0],[s['expected_probabilities'][c] for c in 'NSVF'],atol=1e-7)
 return len(samples)
check('model_reference',modelcheck)
for kind in ['png','pdf']:
 for rec in ['103','106','228']:
  def run(kind=kind,rec=rec):
   x=pd.read_csv(A/'samples'/f'ecg_record_{rec}.csv').ECG.to_numpy()[:3600]; fig=plt.figure(figsize=(12,4)); ax=fig.add_axes([.1,.1,.8,.8]); ax.plot(np.arange(len(x))/360,x,color='black',lw=.65); ax.set_xlim(0,10); lo,hi=min(x)-.3,max(x)+.3; ax.set_ylim(lo,hi); ax.set_xticks(np.arange(0,10,.2)); ax.set_yticks(np.arange(np.ceil(lo*2)/2,hi,.5)); ax.grid(color='#efaaaa'); ax.tick_params(labelbottom=False,labelleft=False,length=0); [s.set_visible(False) for s in ax.spines.values()]; b=io.BytesIO(); fig.savefig(b,format=kind,dpi=300); plt.close(fig); im=image_from_bytes(b.getvalue(),kind); w,h=im.size; crop=[round(.1*w),round(.1*h),round(.9*w),round(.9*h)]; y,q=reconstruct(im,crop,10,(hi-lo)/(crop[3]-crop[1])); n=min(len(x),len(y)); a=x[:n]-np.median(x[:n]); z=y[:n]-np.median(y[:n]); corr=float(np.corrcoef(a,z)[0,1]); rmse=float(np.sqrt(np.mean((a-z)**2))); assert corr>.95 and rmse<.15,(corr,rmse); return {'correlation':corr,'centered_rmse_mV':rmse,'coverage':q['trace_coverage'],'samples':n}
  check(kind+'_'+rec,run)
check('python_syntax',lambda: bool(compileall.compile_dir(str(A.parent),quiet=1)))
out['model_sha256']=hashlib.sha256((A/'ecg_arrhythmia_model.pkl').read_bytes()).hexdigest(); out['limitations']='Controlled plots only; no clinical validation. Full API tests blocked by missing NeuroKit2/WFDB and different sklearn version in this runtime.'
print(json.dumps(out,indent=2)); (Path(__file__).parent/'offline_verification.json').write_text(json.dumps(out,indent=2))
