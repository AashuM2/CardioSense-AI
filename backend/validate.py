"""Local reproducibility and independent INCART evaluation; no training or tuning."""
import json, pathlib, traceback, sys
import numpy as np, pandas as pd
from sklearn.metrics import classification_report, f1_score
from main import A, model, cols, analyze, analyze_signal
from processing.ecg_predictor import predict_ecg_recording
from scipy.signal import resample_poly
out={}
def check(name, fn):
    try: out[name]={'status':'PASS','result':fn()}
    except Exception as e: out[name]={'status':'FAILED','error':str(e)}; traceback.print_exc()
    print(name, out[name],flush=True)
def reference():
    samples=json.loads((A/'api_test_samples.json').read_text()); mapping='NSVF'
    for s in samples:
        x=pd.DataFrame([s['features']])[cols]; assert mapping[int(model.predict(x)[0])]==s['expected_prediction']; np.testing.assert_allclose(model.predict_proba(x)[0],[s['expected_probabilities'][c] for c in mapping],atol=1e-7)
    return len(samples)
def demos():
    expected={'103':(70,68,[68,0,0,0]),'106':(67,65,[65,0,0,0]),'228':(75,73,[28,31,14,0])}
    for k,(d,p,c) in expected.items():
        r=analyze((A/'samples'/f'ecg_record_{k}.csv').read_bytes()); assert (r['detected'],r['processed'],[r['distribution'][i] for i in 'NSVF'])==(d,p,c)
    return expected
def invalid():
    for x,fs in [(np.zeros(3600),360),(np.ones(10),360),(np.full(3600,np.nan),360),(np.ones(3600),0)]:
        try: analyze_signal(x,fs)
        except ValueError: continue
        raise AssertionError('Invalid signal accepted')
    return 4
def external():
    import wfdb
    mapping={**dict.fromkeys('NLRej','N'),**dict.fromkeys('AaJ S'.replace(' ',''),'S'),**dict.fromkeys('VE','V'),'F':'F'}
    truth=[]; pred=[]; tp=fp=fn=0; records=[]; errors=[]
    for n in range(1,76):
        name=f'I{n:02d}'
        try:
            r=wfdb.rdrecord(name,pn_dir='incartdb/1.0.0'); a=wfdb.rdann(name,'atr',pn_dir='incartdb/1.0.0'); idx=r.sig_name.index('II'); assert r.units[idx]=='mV'; from fractions import Fraction
            ratio=Fraction(360/float(r.fs)).limit_denominator(10000); x=resample_poly(r.p_signal[:,idx],ratio.numerator,ratio.denominator); p=predict_ecg_recording(x,model,cols,360); peaks=p['r_peaks']/360; refs=[(s/r.fs,mapping[c]) for s,c in zip(a.sample,a.symbol) if c in mapping]; lookup=dict(zip(p['predictions'].Sample_Position,p['predictions'].Predicted_Class)); i=j=0; matched=0; local_t=[];local_p=[]
            while i<len(refs) and j<len(peaks):
                t,c=refs[i]; delta=peaks[j]-t
                if abs(delta)<=.15:
                    local_t.append(c);local_p.append(lookup.get(int(p['r_peaks'][j]),'MISSED'));i+=1;j+=1;matched+=1
                elif delta<0:j+=1
                else:local_t.append(c);local_p.append('MISSED');i+=1
            for t,c in refs[i:]:local_t.append(c);local_p.append('MISSED')
            truth.extend(local_t);pred.extend(local_p);tp+=matched;fp+=len(peaks)-matched;fn+=len(refs)-matched;records.append(name);print('External',name,'matched',matched,flush=True)
        except Exception as e: errors.append({'record':name,'error':str(e)});print(name,str(e),flush=True)
    if not records: raise RuntimeError('No independent records processed: '+str(errors[:2]))
    return {'dataset':'INCART, standard II (not MLII), resampled; exploratory external test','records':records,'errors':errors,'complete':len(records)==75,'reference_beats':len(truth),'detection_precision':tp/(tp+fp),'detection_recall':tp/(tp+fn),'detection_f1':2*tp/(2*tp+fp+fn),'reference_accuracy':float(np.mean(np.array(truth)==np.array(pred))),'macro_f1':f1_score(truth,pred,labels=list('NSVF'),average='macro',zero_division=0),'classification':classification_report(truth,pred,labels=list('NSVF'),output_dict=True,zero_division=0),'note':'Unmatched predictions counted in detection FP, not classification; missed references count as errors. Records not patients. No clinical validation.'}
check('saved_model',reference);check('demo_regression',demos);check('invalid_inputs',invalid)
if '--external' in sys.argv: check('external_execution',external)
pathlib.Path('../validation').mkdir(exist_ok=True);pathlib.Path('../validation/backend.json').write_text(json.dumps(out,indent=2,default=str))
