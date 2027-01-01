"""R2 independent closure checks against sealed scenario tables, no primary-model imports."""
import csv, hashlib,json,os,math
from collections import defaultdict, Counter
from pathlib import Path
from scipy.integrate import quad
from scipy.optimize import brentq

w=Path(os.environ['W'])
out=Path(os.environ['X'])
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def emit(p,r):
 with (out/p).open('w',newline='') as f:
  d=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n')
  d.writeheader();d.writerows(r)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def same(a,b):
 if not math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-8):raise ValueError((a,b))
def outage():
 # Independent integration dt = C / I(x) dx. Charge is limited to constant current.
 a=read(w/'audit/r1/repeat.json')
 p=a['power_W'];c=.04;esr=.02;cut=16;charge=5;dt=.020
 def span(x,load=p,r=esr):
  lower=cut+r*load/cut
  return quad(lambda u:c*(u+math.sqrt(u*u-4*r*load))/(2*load),lower,x,epsabs=1e-13)[0]
 minstart=brentq(lambda x:span(x)-dt,17,24)
 end=brentq(lambda x:span(24)-span(x)-dt,17,24)
 reset=min(24,end+dt*charge/c)
 first=span(24); second=span(reset)
 same(first,a['times_s'][0]);same(second,a['times_s'][1])
 energy=lambda x:c*x*x/2
 full=c*(24-end)/charge
 result=dict(case='S19 high / 25 degC / 40 mF effective / 20 mohm / 5 A recharge',bus_W=p,initial_J=energy(24),consumed_J=energy(24)-energy(end),load_J=p*dt,esr_J=energy(24)-energy(end)-p*dt,remaining_J=energy(end),end_V=end,recharged_V=reset,recharged_J=energy(reset),recovery_increment_J=energy(reset)-energy(end),charger_esr_J=charge**2*esr*dt,min_second_start_V=minstart,min_gap_second_s=c*(minstart-end)/charge,periodic_min_gap_s=full,min_period_s=dt+full,min_A_in_20ms=charge*full/dt,first_s=first,second_s=second,zero_esr_s=span(24,r=0),extra_90pct_path_s=span(24,p/.9))
 assert first>dt>second and dt<result['min_gap_second_s']<full
 return result

def cooling():
 r=rows(w/'cp7/thermal-limits.csv')
 groups=defaultdict(list);failed=[]
 cases={s['id']:s for s in rows(w/'cp3/OPERATING_SCENARIOS.csv')}
 for x in r:
  p,t,rise,jp,limit=[float(x[k]) for k in ('module_heat_W','temperature_C','inlet_rise_K','jp_K_W','target_C')]
  plate=(80-t-rise)/p;die=(limit-t-rise)/p-jp
  same(float(x['required_max_pa_K_W']),min(plate,die))
  if min(plate,die)>0:continue
  assert die<0<plate and t==50 and jp==.77
  s=x['scenario'];cls=cases[s]
  groups[p,rise,limit].append(s+'-'+x['point'])
  failed.append(x|dict(activity=cls['title'],mode=cls['mode'],state=cls['state'],duration_s=cls['duration_s'],local_air_C=t+rise,plate_limit_C=80,zero_sink_junction_C=t+rise+p*jp,limiting_reference="SoC target",classification="INFEASIBLE_ASSUMED_STEADY_CONDITION",measurement="Validate actual transient Tj and TTP under workload"))
 assert len(failed)==70 and len(r)==4320
 emit('thermal-exceptions.csv',failed)
 return [dict(module_W=p,rise_K=t,target_C=q,count=len(ids),ids=ids) for (p,t,q),ids in sorted(groups.items())]

def supply():
 cases=rows(w/'cp4/budget.csv')
 power=Counter()
 for x in cases:
  if x['feed']=='STORAGE':
   assert x['adapter_W']=='NA'
   continue
  f=lambda k:float(x[k])
  a=f('adapter_W')
  same(a,f('voltage_V')*f('current_A'))
  same(a,sum(f(k+'_W') for k in ('load','contact','bias','conversion','wire','inlet','protection','board')))
  same(f('rating_W'),a*1.25)
  same(f('margin_W'),240-a*1.25)
  power['within reserve' if a<=192 else 'reserve deficit' if a<=240 else 'above ceiling']+=1
  assert (a>192)==(x['scenario'] in ('S12','S13','S22') and x['point']=='high')
 assert len(cases)==1068 and sum(power.values())==1044
 return power
def run():
 assert sha(w/'cp4/budget.csv')==read(w/'audit/budget-check.json')['answer_digest']
 assert sha(w/'cp7/ORION-X64-D01B-Thermal-Budget.csv')==read(w/'audit/r1/heat/thermal-check.json')['answer_digest']
 assert sha(w/'r1sim/ORION-X64-D01B-Simulation.zip')=='a88d71bd11c72925d4d181b6ce92ca57b5bc3777cd59c5452bde8003a3f5c64b'
 checks=dict(outage=outage(),cooling=cooling(),supply=supply(),blind=read(w/'audit/final-P9S5PzTS/controls.json')['counts'],challenge=read(w/'audit/r1/final/results.json')['metrics'])
 (out/'findings.json').write_text(json.dumps(checks,indent=2)+'\n')
 print(checks['outage'],checks['supply'])
if __name__=='__main__':run()
