from pathlib import Path
import hashlib,json,zipfile
import numpy as np,pandas as pd
from scipy.signal import lfilter
p=Path(__file__).resolve().parent
f=p/'energies-2989204-supplementary.csv'; z=p/'energies-17-02898-s001.zip'
prior=json.loads((p/'ICEEE_O4_uncertainty_results.json').read_text())
assert hashlib.sha256(f.read_bytes()).hexdigest()==prior['source_sha256']
with zipfile.ZipFile(z) as arc: assert arc.testzip() is None and arc.read(f.name)==f.read_bytes()
d=pd.read_csv(f); T=d['Top oil [°C]'].to_numpy(); A=d['Ambient [°C]'].to_numpy(); K=(d['Power [MVA]'].to_numpy()/40)**2
assert np.array_equal(pd.to_timedelta(d.Timestamp).dt.total_seconds().to_numpy()/60,np.arange(len(d)))
ok=(T!=0)&(np.abs(T-pd.Series(T).rolling(11,center=True,min_periods=6).median().to_numpy())<=1)&np.isfinite(T)
start,stop,end=2187,13666,15189; o=6460; end4=7940
b=np.array(prior['nominal_o4']['params']); late=min(prior['profile'],key=lambda x:x['train_rmse']); bl=np.array(late['params']); ol=late['minute']
def energ(o):
 e=np.zeros(len(T));e[start:5039]=1;e[o:10828]=1;e[stop:end]=1;return e

def pred(b,idx,e,initial):
 r=np.exp(-1/(60*b[0]));u=A[idx]+b[1]*e[idx]+b[2]*K[idx]
 return np.r_[initial,lfilter([1-r],[1,-r],u[:-1],zi=[r*initial])[0]]
def met(a,m):
 a=a[m];return dict(n=int(len(a)),rmse=float(np.sqrt(np.mean(a*a))),bias=float(np.mean(a)),mae=float(np.mean(abs(a))),max_abs=float(np.max(abs(a))))
ix=np.arange(start,stop); pn=pred(b,ix,energ(o),T[start]); pl=pred(bl,ix,energ(ol),T[start]);
mask=ok[ix].copy();mask[0]=False
assert abs(met(pn-T[ix],mask)['rmse']-prior['nominal_o4']['train_rmse'])<1e-9
assert abs(met(pl-T[ix],mask)['rmse']-late['train_rmse'])<1e-9
j=np.arange(o,end4); nominal=pred(b,j,energ(o),T[o]); timing_only=pred(b,j,energ(ol),T[o]); delayed=pred(bl,j,energ(ol),T[o]); off=pred(b,j,np.zeros(len(T)),T[o]);
phases=[('pre-O4 6h',o-360,o),('O4 first hour',o,o+60),('O4 hours 1-3',o+60,o+180),('O4 hours 3-6',o+180,o+360),('O4 hours 6-12',o+360,o+720),('O4 after 12h',o+720,end4),('O5 loaded',end4,10828),('O6 cooling',10828,stop)]
phase={}
for name,s,e in phases:
 ii=np.arange(s,e);m=ok[ii];phase[name]={'nominal_global':met(pn[ii-start]-T[ii],m),'late_global':met(pl[ii-start]-T[ii],m)}
 if s>=o and e<=end4:
  for label,y in [('nominal_reset',nominal),('timing_only_reset',timing_only),('late_refit_reset',delayed),('unenergised_reset',off)]:phase[name][label]=met(y[ii-o]-T[ii],m)
cols=[c for c in d.columns if c.endswith('[°C]') or c=='Clamp press [MPa]']
# Median on 15 min trailing intervals (except zero uses baseline previous 15 mins). Not detection of switching.
samples=[]
for h in [0,.5,1,2,3,4,6,12,24]:
 k=o+int(h*60);s=k-14;seg=d.iloc[s:k+1]; samples.append({'elapsed_h':h,'minute':k,'time':d.Timestamp[k], 'measured_medians':{c:float(seg[c].median()) for c in cols},'top_oil_instant':float(T[k]),'nominal_reset':float(nominal[k-o]),'timing_only_reset':float(timing_only[k-o]),'late_refit_reset':float(delayed[k-o]),'off_reset':float(off[k-o]),'nominal_global':float(pn[k-start])})
# Local O4 slopes of measured temperature vs first-order predicted slope, exact derivative at onset.
slopes={}
for h in [0.5,1,2,3,4,6,12]:
 k=o+int(h*60); ii=np.arange(o,k+1); m=ok[ii]; slopes[str(h)]={'top_oil_measured_C_per_h':float(np.polyfit((ii[m]-o)/60,T[ii][m],1)[0]),'nominal_reset_C_per_h':float(np.polyfit((ii[m]-o)/60,nominal[ii[m]-o],1)[0]),'radiator_out_C_per_h':float(np.polyfit((ii-o)/60,d['Radiator out [°C]'].to_numpy()[ii],1)[0])}
# Aggregate event-local metrics for original fixed parameters; validation is previously examined, not new holdout.
m=ok[j].copy();m[0]=False
all4={name:met(y-T[j],m) for name,y in [('nominal_reset',nominal),('timing_only_reset',timing_only),('late_refit_reset',delayed),('unenergised_reset',off)]}
res={'source_sha256':prior['source_sha256'],'baseline_reproduced':True,'nominal_parameters':b.tolist(),'late_parameters':bl.tolist(),'nominal_minute':o,'late_minute':ol,'O4_global_initial_prediction_C':float(pn[o-start]),'O4_observed_initial_C':float(T[o]),'instant_nominal_reset_derivative_C_per_h':float((A[o]-T[o]+b[1])/b[0]),'phase_metrics':phase,'O4_reset_metrics':all4,'samples':samples,'slopes':slopes,'limitations':['Pressure proxy not exact breaker timing; delayed timing is diagnostic, not actual switching.','No new fit, no new states; late parameters retrieved from prior calibration.','Reinitialization uses measured O4 state and is a diagnostic, not a forecast.','O4 interval part of calibration; event-local diagnostics not independent validation.','15-min trailing medians descriptive, not sensor time constants.']}
(p/'ICEEE_O4_model_adequacy_results.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
