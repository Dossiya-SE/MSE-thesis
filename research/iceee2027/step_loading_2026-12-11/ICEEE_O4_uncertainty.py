from pathlib import Path
import numpy as np,pandas as pd,json,hashlib,zipfile
from scipy.signal import lfilter
from scipy.optimize import least_squares
p=Path(__file__).parent; f=p/'energies-2989204-supplementary.csv'; z=p/'energies-17-02898-s001.zip'
with zipfile.ZipFile(z) as a: assert a.testzip() is None and a.read(f.name)==f.read_bytes()
d=pd.read_csv(f); T=d['Top oil [°C]'].to_numpy(); A=d['Ambient [°C]'].to_numpy(); K=(d['Power [MVA]'].to_numpy()/40)**2; P=d['Clamp press [MPa]'].to_numpy(); t=pd.to_timedelta(d.Timestamp).dt.total_seconds().to_numpy()/60
assert np.array_equal(t,np.arange(len(t)))
med=pd.Series(T).rolling(11,center=True,min_periods=6).median().to_numpy(); ok=(T!=0)&(np.abs(T-med)<=1)&np.isfinite(T)
start,stop,end=2187,13666,15189; ix=np.arange(start,stop); mask=ok[ix].copy();mask[0]=False; y=T[ix][mask]
vs=max(np.flatnonzero(T[stop:end]==0))+stop+1
while not ok[vs]:vs+=1
vi=np.arange(vs,end); vm=ok[vi].copy();vm[0]=False
def energ(o):
 e=np.zeros(len(T));e[start:5039]=1;e[o:10828]=1;e[stop:end]=1;return e
def pred(b,idx,e):
 r=np.exp(-1/(60*b[0]));u=A[idx]+b[1]*e[idx]+b[2]*K[idx];return np.r_[T[idx[0]],lfilter([1-r],[1,-r],u[:-1],zi=[r*T[idx[0]]])[0]]
def fit(e,target,x0=[10,15,30]):
 return least_squares(lambda b:(pred(b,ix,e)[mask]-target),x0=x0,bounds=([.01,0,0],[1000,np.inf,np.inf]),x_scale='jac',ftol=1e-8,xtol=1e-8,gtol=1e-8)
def rmse(a): return float(np.sqrt(np.mean(a*a)))
def delta(b):
 j=np.arange(7940,7940+1440);r=np.exp(-1/(60*b[0]));return float(b[2]*np.dot((1-r)*r**np.arange(1439,-1,-1),K[j]-K[j][::-1]))
profile=[]
for o in range(6240,6841,10):
 e=energ(o); a=fit(e,y);profile.append(dict(minute=o,time=str(d.Timestamp[o]),params=a.x.tolist(),train_rmse=rmse(a.fun),validation_rmse=rmse((pred(a.x,vi,e)-T[vi])[vm]),delta=delta(a.x)))
o=6460;e=energ(o);a=fit(e,y);r=a.fun; pred_y=y+r; J=a.jac; sv=np.linalg.svd(J/np.linalg.norm(J,axis=0),compute_uv=False)
full=np.full(len(ix),np.nan);full[mask]=r
acf={}
for lag in [1,15,30,60,120,240,360,720,1440]:
 m=np.isfinite(full[:-lag])&np.isfinite(full[lag:]);bad=np.r_[0,np.cumsum(~np.isfinite(full))];m &= (bad[lag+1:]-bad[:-(lag+1)]==0)
 acf[str(lag)]={'pairs':int(m.sum()),'r':float(np.corrcoef(full[:-lag][m],full[lag:][m])[0,1])}
# Exact nonlinear fixed-design block wild bootstrap. Conditional on event proxy, mask, initial temperature and model.
rng=np.random.default_rng(20261211); reps=100; boots=[]
for L in [60,180,360,720]:
 out=[];fails=0
 for k in range(reps):
  off=rng.integers(L); blocks=(np.arange(len(ix))+off)//L; w=rng.choice([-1,1],size=blocks.max()+1)[blocks][mask]; b=fit(e,pred_y+r*w,a.x)
  if b.success and np.all(np.isfinite(b.x)):out.append([*b.x,delta(b.x)])
  else:fails+=1
 v=np.array(out); boots.append(dict(block_minutes=L,n=len(v),failures=fails,quantiles_025_50_975=np.quantile(v,[.025,.5,.975],axis=0).tolist(),correlation=np.corrcoef(v[:,:3],rowvar=False).tolist()))
res=dict(source_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),mask_counts={'calibration':int(mask.sum()),'validation':int(vm.sum())},nominal_o4={'minute':o,'time':str(d.Timestamp[o]),'params':a.x.tolist(),'train_rmse':rmse(a.fun),'validation_rmse':rmse((pred(a.x,vi,e)-T[vi])[vm]),'delta':delta(a.x),'scaled_jac_condition':float(sv[0]/sv[-1])},profile=profile,acf=acf,bootstrap=boots,bootstrap_seed=20261211,parameter_order=['tau_h','beta0_C','beta1_C','signed_original_minus_reverse_C'],pressure_first_drop={'minute':6460,'before':float(P[6459]),'after':float(P[6460])},reference_nominal_o3_plus24=str(d.Timestamp[5039+1440]),reference_nominal_o5_minus24=str(d.Timestamp[7940-1440]))
(p/'ICEEE_O4_uncertainty_results.json').write_text(json.dumps(res,indent=2));print(json.dumps({k:v for k,v in res.items() if k!='profile'},indent=2));print('best grid',min(profile,key=lambda x:x['train_rmse']));print('proxy-window', [v for v in profile if v['minute'] in [6360,6420,6460,6480,6500]])
