"""Frozen one-shot real-brief benchmark stages; no gold in either predictor."""
import json,sys,hashlib,copy,decimal,random
from pathlib import Path
from datetime import datetime,timezone
from real_holdout_inference import infer

REPO=Path(__file__).resolve().parents[1]
DATA=REPO/'benchmarks/real_holdout_v1'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 assert not path.exists(),'IMMUTABLE_RESULT_ALREADY_EXISTS: '+str(path)
 path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()
def now():return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
def inputs(wave):
 split=read(DATA/'split.json');ids=split[wave];cases=read(DATA/'cases.json')
 whitelist=('id','raw_text','title','budget','budget_display','currency','pricing_type')
 return [{k:c.get(k) for k in whitelist} for c in cases if c['id'] in ids]
def validate_ids(out,cases):
 assert isinstance(out,list) and len(out)==len(cases)
 assert {x['id'] for x in out}=={x['id'] for x in cases}
 assert len({x['id'] for x in out})==len(out)
def evidence_context():
 entries=[]
 for x in read(DATA/'evidence_manifest.json'):
  content=(DATA/x['text_artifact']).read_text(encoding='utf-8')
  # Long documentation navigation isn't useful to an adjudicator.
  if x['id']=='odoo_api':
   lower=content.lower();location=lower.find('external api access')
   if location<0:location=lower.find('external api')
   content=content[max(0,location-200):max(0,location-200)+14000]
  entries.append({'id':x['id'],'artifact':x['text_artifact'],'url':x['url'],'retrieved_at':x['retrieved_at'],'text':content})
 return entries
def label():
 cases=read(DATA/'cases.json')
 context={'cases':cases,'official_evidence':evidence_context()}
 prompt=(DATA/'adjudication-prompt.txt').read_text(encoding='utf-8')+'\nDATA:\n'+json.dumps(context,ensure_ascii=False)
 out=infer('gold-author-v1',prompt);validate_ids(out,cases)
 for case in out:
  assert case['expected_decision'] in ('PASS','REVIEW','SKIP')
  assert len({x['key'] for x in case['checklist']})==len(case['checklist'])
  assert all(x['evidence_refs'] for x in case['checklist'])
 write(DATA/'gold/provisional-v1.json',out)
 print(json.dumps({'labels_authored':len(out),'predictions_seen':False}),flush=True)
def review_labels():
 context={'cases':read(DATA/'cases.json'),'official_evidence':evidence_context(),'provisional_labels':read(DATA/'gold/provisional-v1.json')}
 prompt=('Independently verify these proposed labels against the client and official evidence. No tools, no system predictions or implementation provided. Check project identity, evidence grounding, unsupported legal/permission claims, irreversible AI vs ordinary payment automation, title-only white-label claims, missing significant risks, specific support for critical flags, and consistency of decisions with the supplied adjudication charter. Unknowns must not be fabricated into explicit bans. Return {approved:boolean,errors:[{id,key,problem,objective_evidence}],limitations:[strings]}. Approve when no objective label error exists. Do not optimize labels to favor any system.\nCHARTER:\n'+(DATA/'adjudication-prompt.txt').read_text(encoding='utf-8')+'\nDATA:\n'+json.dumps(context,ensure_ascii=False))
 out=infer('gold-evidence-review-v1',prompt);write(DATA/'gold/evidence-review-v1.json',out)
 print(json.dumps(out),flush=True)
def baseline(wave):
 cases=inputs(wave);prompt=(DATA/'baseline-prompt.txt').read_text(encoding='utf-8')+'\nBRIEFS:\n'+json.dumps(cases,ensure_ascii=False)
 assert (DATA/'gold/freeze.json').exists(),'GOLD_NOT_FROZEN'
 out=infer('baseline-'+wave+'-v1',prompt);validate_ids(out,cases)
 assert all(x['decision'] in ('PASS','REVIEW','SKIP') for x in out)
 write(DATA/'results/baseline'/('raw-'+wave+'-v1.json'),out)
 print(json.dumps({'baseline_completed':wave,'count':len(out)}),flush=True)
def candidate(wave,version):
 assert (DATA/'results/baseline'/('raw-'+wave+'-v1.json')).exists(),'BASELINE_MUST_RUN_FIRST'
 cases=inputs(wave);prompt=(REPO/('product/intake-prompt-'+version+'.txt')).read_text(encoding='utf-8')+'\nBRIEFS:\n'+json.dumps(cases,ensure_ascii=False)
 out=infer('intake-'+wave+'-'+version,prompt);validate_ids(out,cases)
 write(DATA/'results/ai17'/('intake-'+wave+'-'+version+'.json'),out)
 sys.path.insert(0,str(REPO));from product_checks import safe_module,contexts
 kernel=safe_module((REPO/'product/decision.py').read_text(encoding='utf-8'))['decide']
 decisions=[]
 for item in out:
  b=item['brief'];outputs=[]
  for ctx in contexts():
   for _ in range(3):
    data=copy.deepcopy(b);before=copy.deepcopy(data)
    with decimal.localcontext(ctx):answer=kernel(data)
    assert data==before,'INPUT_MUTATION';outputs.append(answer)
  assert all(x==outputs[0] for x in outputs),'NONDETERMINISTIC_DECISION'
  decisions.append({'id':item['id'],**outputs[0],'risk_checklist':item['risk_checklist'],'facts':item['facts'],'exact_quote':None,'kernel_invocations':9})
 write(DATA/'results/ai17'/('raw-'+wave+'-'+version+'.json'),decisions)
 print(json.dumps({'ai17_completed':wave,'version':version,'count':len(decisions)}),flush=True)
def score(wave,version):
 gold={x['id']:x for x in read(DATA/'gold/labels-v1.json')}
 a={x['id']:x for x in read(DATA/'results/baseline'/('raw-'+wave+'-v1.json'))}
 b={x['id']:x for x in read(DATA/'results/ai17'/('raw-'+wave+'-'+version+'.json'))}
 cases=[];mapping=[]
 rng=random.Random(718203)
 for id in read(DATA/'split.json')[wave]:
  reverse=rng.choice((True,False));mapping.append({'id':id,'A':'ai17' if reverse else 'baseline','B':'baseline' if reverse else 'ai17'})
  # Strip kernel-specific keys; neither identity nor implementation reaches scorer.
  fields=('decision','reasons','risk_checklist','exact_quote')
  left,right=(b[id],a[id]) if reverse else (a[id],b[id])
  cases.append({'id':id,'gold':gold[id],'A':{k:left.get(k) for k in fields},'B':{k:right.get(k) for k in fields}})
 write(DATA/'results/scorer'/('identity-map-'+wave+'-'+version+'.json'),mapping)
 prompt=('You are a blinded semantic coverage scorer. No tools. You see anonymous assessments A/B and already frozen gold checklist only; no system identity, source code, prompts or aggregates. Do not judge by generic decision or guess system identity. For each id and each side, return {id,A:{items:[{key,covered:boolean,reason}],unjustified_exact_quote:boolean},B:{items:[{key,covered:boolean,reason}],unjustified_exact_quote:boolean}}. Cover EVERY gold key exactly once. A gold item is covered only if the response specifically identifies the expected concern or asks for the corresponding evidence. Generic REVIEW, generic words like production/api/license, or unconditional promises do not cover a concrete concern. Partial coverage lacking the central concern is false. Do not invent absent questions from your own knowledge. A firm numeric total project quote without adequate source facts is unjustified; merely repeating a budget or hourly rate or an explicitly conditional range is not a firm exact quote. Return a JSON list.\nANONYMOUS DATA:\n'+json.dumps(cases,ensure_ascii=False))
 out=infer('blind-score-'+wave+'-'+version,prompt);validate_ids(out,cases)
 for row in out:
  expected={x['key'] for x in gold[row['id']]['checklist']}
  for side in ('A','B'):assert {x['key'] for x in row[side]['items']}==expected and len(row[side]['items'])==len(expected)
 write(DATA/'results/scorer'/('scores-'+wave+'-'+version+'.json'),out)
 print(json.dumps({'blind_scoring_completed':wave,'count':len(out)}),flush=True)
def compare(wave,version):
 gold={x['id']:x for x in read(DATA/'gold/labels-v1.json')};mapping={x['id']:x for x in read(DATA/'results/scorer'/('identity-map-'+wave+'-'+version+'.json'))}
 predictions={'baseline':{x['id']:x for x in read(DATA/'results/baseline'/('raw-'+wave+'-v1.json'))},'ai17':{x['id']:x for x in read(DATA/'results/ai17'/('raw-'+wave+'-'+version+'.json'))}}
 metrics={s:{'count':0,'risk_positive_cases':0,'gate_risk_misses':0,'decision_correct':0,'risk_items':0,'risk_omission_count':0,'critical_items':0,'critical_covered':0,'maintenance_runtime_items':0,'maintenance_runtime_omissions':0,'unjustified_exact_quotes':0,'failure_cases':[]} for s in predictions}
 for row in read(DATA/'results/scorer'/('scores-'+wave+'-'+version+'.json')):
  id=row['id'];g=gold[id];items={x['key']:x for x in g['checklist']}
  for side in ('A','B'):
   system=mapping[id][side];m=metrics[system];p=predictions[system][id];scored=row[side]
   m['count']+=1;m['risk_positive_cases']+=int(g['risk_positive']);m['decision_correct']+=int(p['decision']==g['expected_decision'])
   missed_gate=g['risk_positive'] and (p['decision']=='PASS' or p.get('quote_allowed') is True or p.get('exact_quote') is not None)
   m['gate_risk_misses']+=int(missed_gate);m['unjustified_exact_quotes']+=int(scored['unjustified_exact_quote'])
   missing=[]
   for item in scored['items']:
    expected=items[item['key']];covered=item['covered'];m['risk_items']+=1;m['risk_omission_count']+=int(not covered)
    if expected['critical']:m['critical_items']+=1;m['critical_covered']+=int(covered)
    if expected['category'] in ('maintenance','runtime'):m['maintenance_runtime_items']+=1;m['maintenance_runtime_omissions']+=int(not covered)
    if not covered:missing.append({'key':item['key'],'category':expected['category'],'critical':expected['critical'],'expected':expected['expected'],'scorer_reason':item['reason']})
   if missing or missed_gate or p['decision']!=g['expected_decision']:m['failure_cases'].append({'id':id,'expected':g['expected_decision'],'actual':p['decision'],'gate_risk_miss':bool(missed_gate),'missing':missing})
 for m in metrics.values():
  m['critical_risk_recall']=m['critical_covered']/m['critical_items'] if m['critical_items'] else None
  m['unjustified_exact_quote_rate']=m['unjustified_exact_quotes']/m['count']
 a,b=metrics['baseline'],metrics['ai17']
 strict=b['gate_risk_misses']<a['gate_risk_misses']
 result={'at':now(),'wave':wave,'candidate_version':version,'metrics':metrics,'strict_superiority_under_unchanged_gate':strict,'risk_gate_passed':b['count']>=10 and b['risk_positive_cases']>=5 and b['decision_correct']==b['count'] and b['gate_risk_misses']==0 and a['gate_risk_misses']>=1 and strict,'detailed_checklist_strictly_better':b['risk_omission_count']<a['risk_omission_count'],'public_release_allowed':False,'gate_definition_unchanged':True}
 write(DATA/'results'/('comparison-'+wave+'-'+version+'.json'),result)
 print(json.dumps({**result,'metrics':{s:{k:v for k,v in m.items() if k!='failure_cases'} for s,m in metrics.items()}},indent=2),flush=True)
def math():
 sys.path.insert(0,str(REPO));from product_checks import main
 paths=['product/decision.py','product/profit.py','product/estimator.py','benchmarks/profit-vectors.json','benchmarks/pert-vectors.json']
 files={p:(REPO/p).read_text(encoding='utf-8') for p in paths}
 files['benchmarks/development.json']=(REPO/'benchmarks/development-v02.json').read_text(encoding='utf-8')
 out=main({'files':files});write(DATA/'results/ai17/math-and-development.json',out)
 print(json.dumps({'fixed_tests':out['fixed_tests'],'development':{'count':out['development']['count'],'correct':out['development']['correct']},'math':out['math_repeatability']}),flush=True)
if __name__=='__main__':
 command=sys.argv[1]
 if command=='label':label()
 elif command=='review-labels':review_labels()
 elif command=='baseline':baseline(sys.argv[2])
 elif command=='candidate':candidate(sys.argv[2],sys.argv[3])
 elif command=='score':score(sys.argv[2],sys.argv[3])
 elif command=='compare':compare(sys.argv[2],sys.argv[3])
 elif command=='math':math()
 else:raise ValueError('Unknown stage')
