from pathlib import Path
import sys,json,io,base64
import numpy as np,pandas as pd,joblib
from fastapi import FastAPI,UploadFile,File,HTTPException,Form
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool
from scipy.signal import resample_poly
from fractions import Fraction
from digitize import image_from_bytes,reconstruct
A=Path(__file__).parent/'artifacts';sys.path.insert(0,str(A))
from processing.ecg_predictor import predict_ecg_recording
from processing.ecg_explainer import explain_prediction
app=FastAPI(title='CardioSense AI 2.1'); model=joblib.load(A/'ecg_arrhythmia_model.pkl'); schema=json.loads((A/'feature_schema.json').read_text()); cols=schema['feature_order']
def read(name): return json.loads((A/name).read_text())
@app.get('/health')
def health(): return {'ready':True}
@app.get('/overview')
def overview(): return {'external':read('validation/backend.json')['external_execution']['result'],'metadata':read('model_metadata.json'),'system':read('processing/end_to_end_summary.json'),'importance':pd.read_csv(A/'explainability/global_feature_importance.csv').to_dict('records'),'patients':pd.read_csv(A/'evaluation/final_patient_performance.csv').to_dict('records'),'classes':pd.read_csv(A/'evaluation/final_classification_report.csv').to_dict('records')}
@app.get('/asset/{folder}/{name}')
def asset(folder:str,name:str):
    p=A/folder/name
    if folder not in ['evaluation','processing','explainability'] or p.suffix!='.png' or not p.is_file(): raise HTTPException(404)
    return FileResponse(p)
def analyze_signal(x,fs=360,lead='MLII',unit='mV',source='digital',extra=None):
    if lead not in ['MLII','II']: raise ValueError('Only MLII or experimental Lead II supported')
    if unit not in ['mV','uV','V']: raise ValueError('Unsupported amplitude unit')
    if not 100<=fs<=2000: raise ValueError('Sampling rate must be 100–2000 Hz')
    x=np.asarray(x,dtype=float)*{'mV':1,'uV':.001,'V':1000}[unit]
    if x.ndim!=1 or not np.isfinite(x).all() or not 10<=len(x)/fs<=1800: raise ValueError('Need 10–1800 seconds of finite single-lead samples')
    if np.std(x)<1e-8 or np.max(np.abs(x))>30: raise ValueError('Flat signal or amplitude outside supported range; check units')
    warnings=['Research only: S and F predictions have very low external precision; N does not establish a healthy heart. Probabilities are not clinical confidence.']
    if fs!=360:
        ratio=Fraction(360/fs).limit_denominator(10000); x=resample_poly(x,ratio.numerator,ratio.denominator); warnings.append('Resampled to 360 Hz; accuracy depends on acquisition conditions.')
    if lead!='MLII': warnings.append('Lead II differs from training MLII; experimental inference.')
    if source!='demo': warnings.append('External recording: INCART reference classification was 65.38%; results may not generalize to this recording.')
    if source=='digitized': warnings.append('Experimental image reconstruction; trace and calibration may be inaccurate.')
    r=predict_ecg_recording(x,model,cols,360); stride=max(1,int(np.ceil(len(x)/120000))); ix=np.arange(0,len(x),stride); peaks=r['r_peaks']; rr=np.diff(peaks)/360
    if np.any((rr<.25)|(rr>2.5)): warnings.append('Some detected RR intervals are outside 0.25–2.5 seconds; inspect signal and peaks.')
    if r['processed_heartbeats']/len(peaks)<.9: warnings.append('More than 10% of detected peaks were not classified.')
    return {'duration':r['duration_seconds'],'detected':r['detected_heartbeats'],'processed':r['processed_heartbeats'],'distribution':r['class_distribution'],'wave':np.column_stack([ix/360,r['raw_signal'][ix],r['filtered_signal'][ix]]).tolist(),'peaks':(peaks/360).tolist(),'peak_points':np.column_stack([peaks/360,r['filtered_signal'][peaks]]).tolist(),'beats':r['predictions'].to_dict('records'),'features':r['features'][cols].to_dict('records'),'source':source,'lead':lead,'original_fs':fs,'unit':'mV','warnings':warnings,'median_rate':float(60/np.median(rr)),'digitization':extra}
def analyze(data,fs=360,lead='MLII',unit='mV',kind='csv',source='digital'):
    if kind=='xlsx': df=pd.read_excel(io.BytesIO(data),engine='openpyxl')
    elif kind=='txt': df=pd.read_csv(io.BytesIO(data),sep=None,engine='python')
    else: df=pd.read_csv(io.BytesIO(data))
    df.columns=[str(c).strip().lstrip('\ufeff').strip() for c in df.columns]
    names=[c for c in df.columns if c.casefold()=='ecg']
    if len(names)!=1: raise ValueError('Expected one ECG column. Detected headers: '+', '.join(repr(c)[:80] for c in df.columns[:8]))
    df=df.rename(columns={names[0]:'ECG'})
    if 'Time_Seconds' in df:
        t=pd.to_numeric(df.Time_Seconds,errors='raise').to_numpy(float)
        if not np.isfinite(t).all() or not np.allclose(np.diff(t),1/fs,rtol=.01,atol=1e-6): raise ValueError('Timestamps do not match declared sampling frequency')
    return analyze_signal(pd.to_numeric(df.ECG,errors='raise').to_numpy(float),fs,lead,unit,source)
async def limited(file):
    data=await file.read(25_000_001)
    if len(data)>25_000_000: raise HTTPException(413,'File exceeds 25 MB')
    return data
@app.get('/sample/{record}')
def sample(record:str):
    if record not in ['103','106','228']: raise HTTPException(404)
    return analyze((A/'samples'/f'ecg_record_{record}.csv').read_bytes(),source='demo')
@app.post('/analyze')
async def upload(file:UploadFile=File(...),fs:float=Form(...),lead:str=Form(...),unit:str=Form(...)):
    data=await limited(file); kind=Path(file.filename or '').suffix.lower()[1:]
    if kind not in ['csv','txt','xlsx']: raise HTTPException(422,'Unsupported digital format')
    try: return await run_in_threadpool(analyze,data,fs,lead,unit,kind)
    except Exception as e: raise HTTPException(422,str(e))
@app.post('/preview')
async def preview(file:UploadFile=File(...),page:int=Form(1)):
    data=await limited(file)
    try:
        im=await run_in_threadpool(image_from_bytes,data,'pdf' if (file.filename or '').lower().endswith('.pdf') else 'image',page); b=io.BytesIO(); im.save(b,format='PNG'); return {'image':'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode(),'width':im.width,'height':im.height}
    except Exception as e: raise HTTPException(422,str(e))
@app.post('/digitize')
async def digitize(file:UploadFile=File(...),page:int=Form(1),crop:str=Form(...),seconds:float=Form(...),mv_per_pixel:float=Form(...),lead:str=Form(...)):
    data=await limited(file)
    try:
        def work():
            im=image_from_bytes(data,'pdf' if (file.filename or '').lower().endswith('.pdf') else 'image',page); x,q=reconstruct(im,json.loads(crop),seconds,mv_per_pixel); return analyze_signal(x,360,lead,'mV','digitized',q)
        return await run_in_threadpool(work)
    except Exception as e: raise HTTPException(422,str(e))
@app.post('/explain')
def explain(features:dict):
    try:
        if set(features)!=set(cols) or not np.isfinite([float(features[k]) for k in cols]).all(): raise ValueError('Invalid feature schema')
        return explain_prediction(pd.DataFrame([features]),model,cols)
    except Exception as e: raise HTTPException(422,str(e))
