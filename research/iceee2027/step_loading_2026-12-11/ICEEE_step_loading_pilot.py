import numpy as np, pandas as pd, hashlib, zipfile, json
from pathlib import Path
from scipy.optimize import least_squares, lsq_linear
from scipy.signal import lfilter
p=Path(__file__).parent
f=p/'energies-2989204-supplementary.csv'; z=p/'energies-17-02898-s001.zip'
with zipfile.ZipFile(z) as arc:
 assert arc.testzip() is None and arc.read(f.name)==f.read_bytes()
d=pd.read_csv(f); t=pd.to_timedelta(d.Timestamp).dt.total_seconds().to_numpy()/3600
S=d['Power [MVA]'].to_numpy(); T=d['Top oil [°C]'].to_numpy(); A=d['Ambient [°C]'].to_numpy(); k2=(S/40)**2
assert np.allclose(np.diff(t),1/60)
ops=np.where((S[1:]>0)!=(S[:-1]>0))[0]+1
assert list(ops)==[2187,5039,7940,10828,13666,15189]
# Conservative output flags; no raw data edits. Isolated spikes compared to 11-minute centered median.
med=pd.Series(T).rolling(11,center=True,min_periods=6).median().to_numpy()
flag_zero=T==0; flag_spike=np.abs(T-med)>1
ok=np.isfinite(T)&~flag_zero&~flag_spike
start=2187; stop=13666; end=15189
# Do not initialize from suspicious zero plateau at O7. First usable observation after last zero before end.
vs=max(np.where(flag_zero[stop:end])[0]+stop)+1
while not ok[vs]: vs+=1
train=np.arange(start,stop); valid=np.arange(vs,end)
assert ok[start] and ok[vs]
# Fixed initial observation and piecewise-constant inputs. Exact discrete update.
def pred(par,ix,e):
 tau,b0,b1=par; r=np.exp(-1/(60*tau)); u=A[ix]+b0*e[ix]+b1*k2[ix]
 return np.r_[T[ix[0]],lfilter([1-r],[1,-r],u[:-1],zi=[r*T[ix[0]]])[0]]
def metrics(y,hat,mask):
 err=(hat-y)[mask];return dict(n=int(mask.sum()),RMSE=float(np.sqrt(np.mean(err**2))),MAE=float(np.mean(abs(err))),bias=float(err.mean()))
res=[]
for o4 in [6480,6660,6840]: # hypothetical day 4 12,15,18h, not switching logs
 e=np.zeros(len(T));e[start:5039]=1;e[o4:10828]=1;e[stop:end]=1
 mask=ok[train];mask[0]=False
 vm=ok[valid];vm[0]=False
 fit=least_squares(lambda b:(pred(b,train,e)-T[train])[mask],x0=[10,15,30],bounds=([.01,0,0],[1000,np.inf,np.inf]),x_scale='jac')
 sv=np.linalg.svd(fit.jac/np.linalg.norm(fit.jac,axis=0),compute_uv=False)
 X=np.column_stack([e,k2]); st=lsq_linear(X[train][mask],(T-A)[train][mask],bounds=(0,np.inf)).x
 res.append(dict(O4_assumed=str(d.Timestamp[o4]),params=dict(tau_h=fit.x[0],core_equilibrium_rise_C=fit.x[1],rated_load_equilibrium_rise_C=fit.x[2]),scaled_jac_condition=float(sv[0]/sv[-1]),calibration=metrics(T[train],pred(fit.x,train,e),mask),validation=metrics(T[valid],pred(fit.x,valid,e),vm),static_validation=metrics(T[valid],A[valid]+X[valid]@st,vm),fixed_initial_persistence=metrics(T[valid],np.full(len(valid),T[vs]),vm)))
# descriptive comparison of initial measured state prior to loading and at shared horizon; no equal load or ambient claim
pairs=[]
for i in [7940,13666]:
 r={'event':int(i),'power_mean_first24_MVA':float(S[i:i+1440].mean()),'ambient_mean_first24_C':float(A[i:i+1440].mean()),'top_oil_pre_C':float(T[i-1]),'top_oil_24h_C':float(T[i+1440]),'bottom_oil_pre_C':float(d['Bottom oil [°C]'][i-1])};pairs.append(r)
# Model-only chronology counterfactual: same 24h O5 observed load values, reverse order,
# identical measured ambient and initial temperature; all times energized. No physical experiment implied.
from scipy.signal import lfilter
ix=np.arange(7940,7940+1440); initial=T[ix[0]]
for item in res:
 q=item['params']; r=np.exp(-1/(60*q['tau_h']));
 def terminal(load):
  u=A[ix]+q['core_equilibrium_rise_C']+q['rated_load_equilibrium_rise_C']*load
  return float(lfilter([1-r],[1,-r],u,zi=[r*initial])[0][-1])
 a,b=terminal(k2[ix]),terminal(k2[ix][::-1]);item['O5_24h_counterfactual']={'initial_C':float(initial),'original_terminal_C':a,'reversed_terminal_C':b,'original_minus_reversed_C':a-b}
out=dict(sha256={a.name:hashlib.sha256(a.read_bytes()).hexdigest() for a in [f,z]},rows=len(d),ops=ops.tolist(),flags=dict(zero=int(flag_zero.sum()),local_deviation_gt1=int(flag_spike.sum()),union=int((~ok).sum())),train_start=str(d.Timestamp[start]),train_end=str(d.Timestamp[stop-1]),validation_start=str(d.Timestamp[vs]),validation_end=str(d.Timestamp[end-1]),validation_initial_C=float(T[vs]),initial_unusable_minutes=int(vs-stop),results=res,observed_comparison=pairs)
(p/'ICEEE_step_loading_pilot_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
