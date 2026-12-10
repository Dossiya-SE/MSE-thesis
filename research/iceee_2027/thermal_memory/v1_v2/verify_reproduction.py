#!/usr/bin/env python3
"""Verify November 11 SINTEF thermal-memory experiment, without editing source artifacts.
Usage: python verify_reproduction.py --data PATH --archive DIR --out DIR
Dependencies: numpy. Historical CSV, script, results and manifest must be in archive.
"""
import argparse, csv, hashlib, json, math, platform
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
mfile=a.archive/'RESEARCH_ARCHIVE_MANIFEST_2026-11-11.json';m=json.loads(mfile.read_text());r=json.loads((a.archive/'RESULTS.json').read_text())['SINTEF']
sha=lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
expected={x['filename']:(x['bytes'],x['sha256']) for x in m['latest_run_artifacts']};source=m['original_empirical_inputs'][0];checks={}
for f,exp in [(a.data,(source['size_bytes'],source['SHA256']))]+[(a.archive/f,expected[f]) for f in ['run_advanced_experiments.py','RESULTS.json','sintef_load_order_cases.csv']]:
    actual=(f.stat().st_size,sha(f));checks[f.name]={'bytes':actual[0],'sha256':actual[1],'expected_bytes':exp[0],'expected_sha256':exp[1],'match':actual==exp}
assert all(x['match'] for x in checks.values()),'Integrity failure; stop before reproduction'
with a.data.open(newline='') as f: rows=list(csv.DictReader(f))
t=np.array([x['Timestamp'].replace(' ','T') for x in rows],dtype='datetime64[s]');I,A,Y=[np.array([float(x[k]) for x in rows]) for k in ['Current [A]','Ambient [degC]','Top oil [degC]']];assert np.isfinite([I,A,Y]).all()
n=len(t);dt=np.diff(t).astype('timedelta64[s]').astype(int);good=np.flatnonzero(dt==3600);cut=int(.7*n);tr=good[good+1<cut];te=good[good>=cut];ref=float(np.median(I[:cut]));q=(I/ref)**2
assert (n,len(tr),len(te),ref)==(r['row_count'],r['training_pairs'],r['holdout_pairs'],r['Iref_training_median_A'])
# Independent OLS in affine recurrence: Delta T = a*(ambient-T)+b*q+c.
X=np.column_stack([A[tr]-Y[tr],q[tr],np.ones(len(tr))]);target=Y[tr+1]-Y[tr];beta,_,rank,sv=np.linalg.lstsq(X,target,rcond=None);aa,b,c=beta;assert rank==3 and 0<aa<1
ols=np.array([-1/math.log1p(-aa),c/aa,b/aa]);rp=r['params_effective'];fixed=np.array([rp['tau_h'],rp['ambient_offset_C'],rp['Iref_current_sq_gain_C']]);lower=np.array([.25,-40,0]);upper=np.array([200,90,100]);assert np.all(ols>=lower) and np.all(ols<=upper)
# Exact historical selection, then independently verify each individual interval.
starts=[s for s in range(cut,n-24,24) if int((t[s+24]-t[s]).astype('timedelta64[s]').astype(int))==86400];assert all(np.all(dt[s:s+24]==3600) for s in starts)
with (a.archive/'sintef_load_order_cases.csv').open(newline='') as f: reader=csv.DictReader(f);arch=list(reader);cols=reader.fieldnames[1:]
assert len(starts)==len(arch)==106 and [str(t[s]) for s in starts]==[x['start'] for x in arch]
assert len(set(x['start'] for x in arch))==106
archv=np.array([[float(x[k]) for k in cols] for x in arch]);assert archv.shape==(106,6) and np.isfinite(archv).all()
# Independent solution using the closed-form convolution at each prefix, not the historical loop.
def predict(par):
    tau,d,g=par;alpha=math.exp(-1/tau);out=[];analytical=[];exposure=[]
    for s in starts:
        v=q[s:s+24];asc=np.sort(v);desc=asc[::-1];paths=[]
        for u in [v,desc,asc]:
            forcing=A[s:s+24]+d+g*u
            path=[Y[s]]+[alpha**k*Y[s]+(1-alpha)*math.fsum(float(forcing[j])*alpha**(k-1-j) for j in range(k)) for k in range(1,25)]
            paths.append(path)
        out.append([v[-1] for v in paths]+[max(v) for v in paths]);analytical.append((1-alpha)*g*math.fsum(alpha**(23-j)*float(asc[j]-desc[j]) for j in range(24)));exposure.append(max(abs(math.fsum(u)-math.fsum(v)) for u in [asc,desc]))
    return np.array(out),np.array(analytical),max(exposure)
v1,an,ex=predict(fixed);v2,an2,ex2=predict(ols);d1=v1-archv;d2=v2-archv
# Same-parameter reference tolerance, established before execution; refit differences reported separately.
tol=1e-9
with (a.out/'window_comparisons.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['start','output','archived_C','fixed_reproduced_C','fixed_signed_error_C','refitted_reproduced_C','refitted_signed_error_C']);
    for i,s in enumerate(starts):
        for j,k in enumerate(cols):w.writerow([str(t[s]),k,archv[i,j],v1[i,j],d1[i,j],v2[i,j],d2[i,j]])
def stat(v):
    return {'median_terminal_C':float(np.median(abs(v[:,2]-v[:,1]))),'max_terminal_C':float(np.max(abs(v[:,2]-v[:,1]))),'median_peak_C':float(np.median(abs(v[:,5]-v[:,4])))}
def err(d):
    i,j=np.unravel_index(np.argmax(abs(d)),d.shape);return {'max_abs_C':float(abs(d[i,j])),'rmse_C':float(np.sqrt(np.mean(d*d))),'mean_abs_C':float(np.mean(abs(d))),'max_location':[str(t[starts[i]]),cols[j]],'bit_exact_float_count':int(np.sum(d==0)),'within_1e_9_C':int(np.sum(abs(d)<=tol)),'by_output':{k:float(np.max(abs(d[:,j]))) for j,k in enumerate(cols)}}
def sse(par):
    tau,d,g=par;alpha=math.exp(-1/tau);return float(np.sum((alpha*Y[tr]+(1-alpha)*(A[tr]+d+g*q[tr])-Y[tr+1])**2))
report={'hashes':checks,'manifest_sha256_observed_unanchored':sha(mfile),'rows':n,'missing_by_column':{k:sum(x[k] in ('','NaN','nan') for x in rows) for k in rows[0]},'timestamp_nonhourly_intervals':[{'start':str(t[i]),'end':str(t[i+1]),'seconds':int(dt[i])} for i in np.flatnonzero(dt!=3600)],'cutoff_index':cut,'cutoff_timestamp':str(t[cut]),'training_pairs':len(tr),'holdout_pairs':len(te),'boundary_pair_excluded':bool(cut-1 in good),'windows':len(starts),'candidate_windows':len(range(cut,n-24,24)),'strict_hourly_windows':len(starts),'excluded_window_starts':[str(t[s]) for s in range(cut,n-24,24) if s not in starts],'first_window':str(t[starts[0]]),'last_window':str(t[starts[-1]]),'Iref_A':ref,'archived_parameters_tau_d_g':fixed.tolist(),'OLS_parameters_tau_d_g':ols.tolist(),'parameter_delta':(ols-fixed).tolist(),'OLS_rank':int(rank),'OLS_design_condition':float(sv[0]/sv[-1]),'SSE_archived':sse(fixed),'SSE_OLS':sse(ols),'archived_stats':stat(archv),'fixed_stats':stat(v1),'OLS_stats':stat(v2),'fixed_errors':err(d1),'OLS_errors':err(d2),'analytical_endpoint_max_error_C':float(np.max(abs(v1[:,2]-v1[:,1]-an))),'max_normalized_squared_exposure_difference':ex,'fixed_pass':bool(np.all(abs(d1)<=tol)),'python':platform.python_version(),'numpy':np.__version__}
(a.out/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));assert report['fixed_pass']
