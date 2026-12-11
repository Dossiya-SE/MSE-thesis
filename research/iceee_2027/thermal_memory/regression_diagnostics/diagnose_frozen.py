#!/usr/bin/env python3
"""Frozen-model diagnostics after Jauregui-Rivera & Tylavsky (2008), Part I §V and Part II §§IV–VI.
No parameter fit, bootstrap, or new multi-step trajectory. NumPy only.
Usage: python diagnose_frozen.py --data PATH --verification PATH --windows PATH --out DIR
"""
import argparse, csv, hashlib, json, math, platform
from pathlib import Path
import numpy as np

p=argparse.ArgumentParser()
for arg in ('data','verification','windows','out'): p.add_argument('--'+arg,type=Path,required=True)
a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
expected={'data':'6aa7384867aace7b697b9e17778decbbdbde280db1fd7983faee08c259b19e51','verification':'8036b4f7b24b2112ee9abf6aa7b099757c8b29ed54bbf19fc44d1f489d55d952','windows':'199990e671d75301662b3a54ab75695d1f93a917635b13ed36423d8b3c4405c7'}
hashes={k:hashlib.sha256(getattr(a,k).read_bytes()).hexdigest() for k in expected}; assert hashes==expected, 'Frozen input integrity failure'
r=json.loads(a.verification.read_text()); assert r['fixed_pass'] and r['fixed_errors']['within_1e_9_C']==636
with a.data.open(newline='') as f: rows=list(csv.DictReader(f))
t=np.array([x['Timestamp'] for x in rows],dtype='datetime64[s]'); I,A,Y=[np.array([float(x[k]) for x in rows]) for k in ('Current [A]','Ambient [degC]','Top oil [degC]')]
assert np.isfinite([I,A,Y]).all(); dt=np.diff(t).astype('timedelta64[s]').astype(int); good=np.flatnonzero(dt==3600); cut=r['cutoff_index']; tr=good[good+1<cut]; te=good[good>=cut]; assert (len(t),len(tr),len(te))==(8592,6012,2576)
tau,d,g=r['archived_parameters_tau_d_g']; alpha=math.exp(-1/tau); q=(I/r['Iref_A'])**2; beta=np.array([1-alpha,(1-alpha)*g,(1-alpha)*d]); n=len(tr)
def design(ix): return np.column_stack((A[ix]-Y[ix],q[ix],np.ones(len(ix))))
X=design(tr); Xt=design(te); yhat=Y[tr]+X@beta; yhat_te=Y[te]+Xt@beta; e=Y[tr+1]-yhat; e_te=Y[te+1]-yhat_te
# Center and scale only nonconstant predictors, population SD; retain intercept of ones.
mu=X[:,:2].mean(0); sd=X[:,:2].std(0); Z=np.column_stack(((X[:,:2]-mu)/sd,np.ones(n)))
s=np.linalg.svd(X,compute_uv=False); sz=np.linalg.svd(Z,compute_uv=False); R=Z[:,:2].T@Z[:,:2]/n; vif=1/(1-R[0,1]**2); assert np.allclose(np.diag(np.linalg.solve(R,np.eye(2))),vif)
Q,_=np.linalg.qr(X,mode='reduced'); lev=(Q*Q).sum(1); assert abs(lev.sum()-3)<1e-10 and np.all(lev<1)
# Classical internal studentization as a descriptive diagnostic only; serial dependence and lagged measured output prevent iid inference.
sigma=math.sqrt(float(e@e)/(n-X.shape[1])); stud=e/(sigma*np.sqrt(1-lev)); assert np.isfinite(stud).all()
assert abs(float(e@e)-r['SSE_archived'])<1e-8
# Historical archived original-order multi-step outputs only; compare to measured endpoints and maxima.
with a.windows.open(newline='') as f: w=list(csv.DictReader(f))
lookup={str(ts):i for i,ts in enumerate(t)}; starts=[k for k in range(cut,len(t)-24,24) if np.all(dt[k:k+24]==3600)]; assert len(starts)==106
assert len(w)==636 and len({(row['start'],row['output']) for row in w})==636
end=[]; peak=[]; end_p=[]; peak_p=[]
for row in w:
    if row['output'] not in ('original_final_C','original_max_C'): continue
    k=lookup[row['start']]; assert k in starts; pred=float(row['archived_C']); assert abs(pred-float(row['fixed_reproduced_C']))<=1e-9
    if row['output']=='original_final_C': end.append(Y[k+24]-pred); end_p.append(Y[k+24]-Y[k])
    else: peak.append(max(Y[k:k+25])-pred); peak_p.append(max(Y[k:k+25])-Y[k])
assert len(end)==len(peak)==106
errors={'train_1h':e,'holdout_1h':e_te,'holdout_24h_terminal':np.array(end),'holdout_24h_peak':np.array(peak),'persistence_1h':Y[te+1]-Y[te],'persistence_24h_terminal':np.array(end_p),'persistence_24h_peak':np.array(peak_p)}
def stats(v):
    v=np.asarray(v); return {'n':len(v),'mean_obs_minus_pred_C':float(v.mean()),'rmse_C':float(np.sqrt(np.mean(v*v))),'mae_C':float(np.mean(abs(v))),'min_C':float(min(v)),'max_C':float(max(v)),'abs_q95_C':float(np.quantile(abs(v),.95)),'abs_q99_C':float(np.quantile(abs(v),.99)),'within_0p5_C_fraction':float(np.mean(abs(v)<=.5)),'within_1_C_fraction':float(np.mean(abs(v)<=1))}
# Equal-count bins; stable ordering, ties may straddle bins. Publish summaries rather than individual measurement records.
bins=[]; summary={}
for name,x,v in [('train_fitted_C',yhat,stud),('train_ambient_minus_top_C',X[:,0],stud),('train_q',X[:,1],stud),('holdout_fitted_C',yhat_te,e_te),('holdout_ambient_minus_top_C',Xt[:,0],e_te),('holdout_q',Xt[:,1],e_te)]:
    b=[]
    for j,ix in enumerate(np.array_split(np.argsort(x,kind='stable'),10),1):
        vv=v[ix]; xx=x[ix]; b.append([name,j,len(ix),float(min(xx)),float(max(xx)),float(np.mean(xx)),float(np.mean(vv)),float(np.quantile(vv,.05)),float(np.median(vv)),float(np.quantile(vv,.95)),float(np.std(vv))])
    bins.extend(b); summary[name]={'pearson':float(np.corrcoef(x,v)[0,1]),'min_bin_mean':min(row[6] for row in b),'max_bin_mean':max(row[6] for row in b),'min_bin_sd':min(row[-1] for row in b),'max_bin_sd':max(row[-1] for row in b)}
with (a.out/'residual_bins.csv').open('w',newline='') as f:
    wri=csv.writer(f,lineterminator='\n');wri.writerow(['series','bin','n','x_min','x_max','x_mean','error_mean','error_q05','error_median','error_q95','error_sd']);wri.writerows(bins)
# Signed error duration: decreasing errors, percentile grid 0..100; absolute error exceedance included separately.
percent=np.arange(101); curves=[]
for name,v in errors.items():
    for pct,sv,av in zip(percent,np.quantile(v,1-percent/100),np.quantile(abs(v),1-percent/100)): curves.append([name,int(pct),float(sv),float(av)])
with (a.out/'error_duration.csv').open('w',newline='') as f:
    wr=csv.writer(f,lineterminator='\n');wr.writerow(['series','percent_rank_from_largest','signed_error_C','absolute_error_C']);wr.writerows(curves)
# Portable SVG graphics, generated from summaries. No external plotting dependency.
def svg_frame(title,w=900,h=620): return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/><g font-family="sans-serif" fill="#17202a"><text x="24" y="28" font-size="20" font-weight="bold">{title}</text>']
def panel(parts,x,y,w,h,title,xlabel,ylabel,series,yrange=None):
    left=x+59; top=y+31; ww=w-82; hh=h-78
    xs=[a for _,pts,_ in series for a,b in pts]; ys=[b for _,pts,_ in series for a,b in pts]; lo,hi=min(xs),max(xs); yl,yh=yrange or (min(ys),max(ys)); pad=.06*(yh-yl or 1); yl-=pad; yh+=pad
    fx=lambda v:left+(v-lo)/(hi-lo or 1)*ww; fy=lambda v:top+hh-(v-yl)/(yh-yl or 1)*hh
    parts.append(f'<text x="{x+8}" y="{y+16}" font-size="13" font-weight="bold">{title}</text>')
    for v in np.linspace(yl,yh,5):
        yy=fy(v); parts.append(f'<line x1="{left}" x2="{left+ww}" y1="{yy:.2f}" y2="{yy:.2f}" stroke="#dddddd"/><text x="{left-7}" y="{yy+4:.2f}" text-anchor="end" font-size="10">{v:.2f}</text>')
    for v in np.linspace(lo,hi,5): parts.append(f'<text x="{fx(v):.2f}" y="{top+hh+15}" text-anchor="middle" font-size="10">{v:.2f}</text>')
    if yl<=0<=yh: parts.append(f'<line x1="{left}" x2="{left+ww}" y1="{fy(0):.2f}" y2="{fy(0):.2f}" stroke="#666" stroke-dasharray="4 3"/>')
    for label,pts,color in series:
        path=' '.join(f'{fx(a):.2f},{fy(b):.2f}' for a,b in pts);parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="1.9"/>')
    parts.append(f'<text x="{left+ww/2}" y="{top+hh+30}" font-size="11" text-anchor="middle">{xlabel}</text><text transform="translate({x+12},{top+hh/2}) rotate(-90)" font-size="10" text-anchor="middle">{ylabel}</text>')
parts=svg_frame('Frozen-model residual diagnostics: decile summaries',900,720)
for j,name in enumerate(summary):
    b=[z for z in bins if z[0]==name]; series=[('mean',[(z[5],z[6]) for z in b],'#2166ac'),('5th percentile',[(z[5],z[7]) for z in b],'#999999'),('95th percentile',[(z[5],z[9]) for z in b],'#999999')]; panel(parts,(j%2)*450,44+(j//2)*218,450,218,name.replace('_',' '),'Predictor value','Internal studentized' if name.startswith('train') else 'Error (°C)',series)
parts.append('<text x="24" y="709" font-size="11">Blue: bin mean; grey: within-bin 5th and 95th percentiles (not confidence limits).</text></g></svg>');(a.out/'residual_diagnostics.svg').write_text('\n'.join(parts)+'\n')
parts=svg_frame('Signed and absolute error duration: frozen model and persistence',900,720)
for j,(name,base) in enumerate([('holdout_1h','persistence_1h'),('holdout_24h_terminal','persistence_24h_terminal'),('holdout_24h_peak','persistence_24h_peak')]):
    for k,idx in enumerate((2,3)):
        series=[(nm,[(z[1],z[idx]) for z in curves if z[0]==nm],color) for nm,color in [(name,'#2166ac'),(base,'#b35806')]]; panel(parts,k*450,44+j*218,450,218,name.replace('_',' ')+(' signed' if k==0 else ' absolute'),'Percent rank from largest','Error (°C)',series)
parts.append('<text x="24" y="709" font-size="11">Blue: archived thermal model; orange: persistence. Quantile grid 0–100%, linear interpolation.</text></g></svg>');(a.out/'error_duration.svg').write_text('\n'.join(parts)+'\n')
report={'hashes':hashes,'source_DOIs':['10.1109/TPWRD.2007.905555','10.1109/TPWRD.2007.905576'],'n_train':n,'n_holdout':len(te),'n_windows':106,'frozen_tau_d_g':r['archived_parameters_tau_d_g'],'Iref_A':r['Iref_A'],'alpha':alpha,'affine_beta':beta.tolist(),'rank':int(np.linalg.matrix_rank(X)),'raw_singular_values':s.tolist(),'raw_condition_X':float(s[0]/s[-1]),'raw_condition_gram':float((s[0]/s[-1])**2),'standardized_singular_values':sz.tolist(),'standardized_condition_X':float(sz[0]/sz[-1]),'standardized_condition_gram':float((sz[0]/sz[-1])**2),'predictor_means':mu.tolist(),'predictor_population_sd':sd.tolist(),'predictor_correlation':float(R[0,1]),'VIF':{'ambient_minus_top':float(vif),'normalized_current_squared':float(vif)},'studentized_training':{'formula':'e / (sqrt(SSE/(n-p))*sqrt(1-h_ii)); archived coefficients; descriptive only','sigma_C':sigma,'leverage_sum':float(lev.sum()),'max_leverage':float(lev.max()),'min':float(stud.min()),'max':float(stud.max()),'count_abs_gt_2':int(np.sum(abs(stud)>2)),'count_abs_gt_3':int(np.sum(abs(stud)>3)),'quantiles_01_05_50_95_99':np.quantile(stud,[.01,.05,.5,.95,.99]).tolist()},'binned_diagnostics':summary,'errors':{k:stats(v) for k,v in errors.items()},'new_calibrations':0,'new_bootstrap_refits':0,'new_multistep_simulations':0,'limitations':['Internal studentization is a descriptive fixed-coefficient scale, not iid t inference; lagged measured output and serial dependence remain.','Standardization is for conditioning diagnostics only; VIF excludes intercept.','Binned residual summaries can conceal finer structure; no independent physical validation or calibrated predictive intervals.','Error duration curves lose chronology; use V3 ACF for serial dependence.','Measured future inputs used in hindcast; counterfactual structural error unresolved.'],'python':platform.python_version(),'numpy':np.__version__}
(a.out/'diagnostics.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
