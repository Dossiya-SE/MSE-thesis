import numpy as np, json, csv, hashlib, argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--verification',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
r=json.loads(a.verification.read_text());assert hashlib.sha256(a.data.read_bytes()).hexdigest()==r['hashes']['Barug2025_sensordata.csv']['sha256']
with a.data.open(newline='') as f: rows=list(csv.DictReader(f))
t=np.array([x['Timestamp'] for x in rows],dtype='datetime64[h]'); I,A,Y=[np.array([float(x[k]) for x in rows]) for k in ['Current [A]','Ambient [degC]','Top oil [degC]']]; n=len(t);cut=r['cutoff_index'];good=np.flatnonzero(np.diff(t).astype(int)==1);tr=good[good+1<cut];te=good[good>=cut];q=(I/r['Iref_A'])**2;assert (len(tr),len(te))==(6012,2576)
tau,d,g=r['archived_parameters_tau_d_g'];alpha=np.exp(-1/tau);beta=np.array([1-alpha,(1-alpha)*g,(1-alpha)*d]);X=np.column_stack([A[tr]-Y[tr],q[tr],np.ones(len(tr))]);e=Y[tr+1]-Y[tr]-X@beta;score=X*e[:,None];G=X.T@X/len(tr); influence=np.linalg.solve(G,score.T).T
starts=[s for s in range(cut,n-24,24) if np.all(np.diff(t[s:s+25]).astype(int)==1)];assert len(starts)==106
v=np.sort(np.array([q[s:s+24] for s in starts]),axis=1);delta=v-v[:,::-1];powers=np.arange(23,-1,-1);D=beta[1]*(delta@alpha**powers);order=np.argsort(D);mid=order[52:54];grad=np.array([-beta[1]*np.mean(delta[mid]@(np.where(powers>0,powers*alpha**(powers-1),0))),np.mean(delta[mid]@alpha**powers),0]);goal=influence@grad
Z=np.column_stack([e,score,influence,goal,e*e]);names=['residual','score_a','score_b','score_c','influence_a','influence_b','influence_c','median_influence','residual_squared'];tt=t[tr].astype(int);z=Z-Z.mean(0);var=np.mean(z*z,axis=0);ac=[]; counts=[]
# gap-aware pairs: only within uninterrupted segments, lag in actual hours
seg=np.cumsum(np.r_[0,np.diff(tt)!=1]);M=672
for lag in range(M+1):
    if lag==0: l=np.arange(len(tr));rr=l
    else: l=np.arange(len(tr)-lag);rr=l+lag;keep=seg[l]==seg[rr];l=l[keep];rr=rr[keep]
    counts.append(len(l));ac.append(np.mean(z[l]*z[rr],axis=0)/var)
ac=np.array(ac); lags=[1,2,6,12,24,48,72,96,120,168,240,336,504,672];
# Bartlett tapered long-run variance relative to variance; denominator n and gap-aware counts.
lengths=[24,72,168,336,672]; lrv={str(L):(1+2*np.sum((1-np.arange(1,L)/L)[:,None]*ac[1:L]*np.array(counts[1:L])[:,None]/len(tr),axis=0)).tolist() for L in lengths}
# empirical month summaries, not independent tests
months=t[tr].astype('datetime64[M]').astype(str);monthly=[]
for m in np.unique(months):
 k=months==m;monthly.append(dict(month=m,n=int(k.sum()),ambient_mean=float(A[tr][k].mean()),current_mean=float(I[tr][k].mean()),residual_mean=float(e[k].mean()),residual_rmse=float(np.sqrt(np.mean(e[k]**2))),score_mean_standardized=(score[k].mean(0)/score.std(0)).tolist(),median_influence_mean=float(goal[k].mean())))
# month-stratified delete-month OLS: diagnostic only, not alternative reference model
loo=[]
for m in np.unique(months):
 k=months!=m;b=np.linalg.lstsq(X[k],(Y[tr+1]-Y[tr])[k],rcond=None)[0];dd=b[1]*(delta@(1-b[0])**powers);loo.append(dict(month=m,median=float(np.median(dd)),tau=float(-1/np.log1p(-b[0]))))
# inspect hour-of-day summaries and held-out errors without refitting
hour=tt%24; hourly=[dict(hour=h,n=int((hour==h).sum()),mean=float(e[hour==h].mean()),rmse=float(np.sqrt(np.mean(e[hour==h]**2)))) for h in range(24)]
et=Y[te+1]-Y[te]-(1-alpha)*(A[te]-Y[te]+d+g*q[te]);
# Descriptive sensitivity to recurring hour and calendar-month effects; no model change.
# Two-way least squares removes additive month and hour means jointly, with reference levels.
H=np.column_stack([np.ones(len(tr))]+[(months==m).astype(float) for m in np.unique(months)[1:]]+[(hour==h).astype(float) for h in range(1,24)])
Zadj=Z-H@np.linalg.lstsq(H,Z,rcond=None)[0]; va=np.mean(Zadj**2,axis=0); adjusted=[]
for lag in range(M+1):
 l=np.arange(len(tr)-lag);rr=l+lag;keep=seg[l]==seg[rr];l=l[keep];rr=rr[keep];adjusted.append(np.mean(Zadj[l]*Zadj[rr],axis=0)/va)
adjusted=np.array(adjusted)
adj_lrv={str(L):(1+2*np.sum((1-np.arange(1,L)/L)[:,None]*adjusted[1:L]*np.array(counts[1:L])[:,None]/len(tr),axis=0)).tolist() for L in lengths}
# Exact linearized MBB variance for the actual gap-safe candidate-block sampler, no Monte Carlo.
# Includes fixed-length last truncated block as in original bootstrap.
cp=np.r_[0.,np.cumsum(goal)];mbb={}
for L in lengths:
 js=np.arange(len(tr)-L+1);js=js[seg[js]==seg[js+L-1]];k,rem=divmod(len(tr),L);sums=cp[js+L]-cp[js];last=cp[js+rem]-cp[js];mean=(k*sums.mean()+last.mean())/len(tr);se=np.sqrt(k*sums.var()+last.var())/len(tr);mbb[str(L)]={'admissible_starts':len(js),'complete_blocks':k,'last_length':rem,'linearized_bootstrap_mean_shift_C':float(mean),'linearized_bootstrap_sd_C':float(se)}
report=dict(n=len(tr),segments=[int(np.sum(seg==s)) for s in np.unique(seg)],training_residual_mean=float(e.mean()),training_rmse=float(np.sqrt(np.mean(e*e))),holdout_rmse=float(np.sqrt(np.mean(et*et))),median_reference=float(np.median(D)),gradient=grad.tolist(),central_windows=[str(t[starts[i]]) for i in mid],series=names,acf={str(L):ac[L].tolist() for L in lags},pair_counts={str(L):counts[L] for L in lags},bartlett_lrv_ratio=lrv,monthly=monthly,leave_month_out=loo,hourly=hourly,score_mean=score.mean(0).tolist(),adjusted_acf={str(L):adjusted[L].tolist() for L in lags},adjusted_bartlett_lrv_ratio=adj_lrv,linearized_mbb=mbb,new_bootstrap_refits=0,diagnostic_leave_month_out_refits=len(loo))
(a.out/'dependence_diagnostics.json').write_text(json.dumps(report,indent=2)+'\n');
with (a.out/'acf.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['lag_h','pairs']+names);w.writerows([[k,counts[k],*ac[k]] for k in range(M+1)])
print(json.dumps({k:report[k] for k in ['adjusted_acf','adjusted_bartlett_lrv_ratio','linearized_mbb','diagnostic_leave_month_out_refits']},indent=2))
