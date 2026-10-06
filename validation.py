import json
import os
import subprocess
import sys
from pathlib import Path
from engine import Gate


def fixture_shape(cases,minimum):
    if not isinstance(cases,list): raise Gate('BENCHMARK_TOP_LEVEL_ARRAY_REQUIRED')
    if len(cases)<minimum: raise Gate('BENCHMARK_CASE_COUNT')
    try:
        ids=[x['id'] for x in cases]
        if len(ids)!=len(set(ids)): raise Gate('BENCHMARK_DUPLICATE_ID')
        canonical=[json.dumps(x['brief'],sort_keys=True) for x in cases]
        if len(canonical)!=len(set(canonical)): raise Gate('BENCHMARK_DUPLICATE_BRIEF')
        if not all(x['expected_decision'] in ('PASS','REVIEW','SKIP') for x in cases): raise Gate('BENCHMARK_LABEL_INVALID')
    except (KeyError,TypeError): raise Gate('BENCHMARK_SHAPE') from None


def validator(root,store):
    def validate(step,files,cp,head):
        paths=[p for x in cp['completed'] for p in x['hashes'] if p.startswith(('product/','benchmarks/'))]
        if paths: existing=store.files(paths,head)
        else: existing={}
        merged={**existing,**files}
        if step['id']=='reuse-license-v01':
            schema=json.loads(files['schemas/reuse-evidence.json'])
            spec=files['specs/reuse-license-v0.1.md']
            if not isinstance(schema,dict) or schema.get('type')!='object': raise Gate('EVIDENCE_SCHEMA_INVALID')
            if len(spec)<1800 or spec.count('https://')<3: raise Gate('RESEARCH_EVIDENCE_INCOMPLETE')
        if step['id']=='profit-math-v01' and len(json.loads(files['benchmarks/profit-vectors.json']))<8:
            raise Gate('PROFIT_VECTORS_INCOMPLETE')
        if step['id']=='pert-delivery-v01' and len(json.loads(files['benchmarks/pert-vectors.json']))<8:
            raise Gate('PERT_VECTORS_INCOMPLETE')
        if 'benchmarks/development.json' in merged:
            fixture_shape(json.loads(merged['benchmarks/development.json']),30)
        if 'benchmarks/holdout.json' in merged:
            holdout=json.loads(merged['benchmarks/holdout.json']); fixture_shape(holdout,10)
            dev=json.loads(merged['benchmarks/development.json'])
            d={json.dumps(x['brief'],sort_keys=True) for x in dev}
            if any(json.dumps(x['brief'],sort_keys=True) in d for x in holdout): raise Gate('HOLDOUT_OVERLAP')
        clean={k:v for k,v in os.environ.items() if k.upper() in ('PATH','SYSTEMROOT','WINDIR','TEMP','TMP')}
        if any(p.endswith('.py') for p in merged):
            try:
                proc=subprocess.run([sys.executable,'-I',str(Path(root)/'product_checks.py')],
                    input=json.dumps({'files':merged}),text=True,capture_output=True,env=clean,timeout=30)
            except subprocess.TimeoutExpired:
                raise Gate('PRODUCT_EXECUTION_TIMEOUT') from None
            try: outcome=json.loads(proc.stdout)
            except ValueError: raise Gate('PRODUCT_ACCEPTANCE_FAILED') from None
            if proc.returncode: raise Gate('PRODUCT_ACCEPTANCE_FAILED')
        else: outcome={'fixed_tests':0}
        for name in ('development','holdout'):
            if name in outcome and outcome[name]['correct']!=outcome[name]['count']:
                raise Gate('BENCHMARK_GATE_FAILED_'+name.upper())
        if step['id']=='baseline-comparison-v01':
            baseline=json.loads(files['benchmarks/raw-model.json']); holdout=json.loads(merged['benchmarks/holdout.json'])
            if len(baseline)!=len(holdout) or len({x['id'] for x in baseline})!=len(baseline): raise Gate('BASELINE_SHAPE')
            mapping={x['id']:x['decision'] for x in baseline}
            if set(mapping)!={x['id'] for x in holdout} or any(x not in ('PASS','REVIEW','SKIP') for x in mapping.values()): raise Gate('BASELINE_SHAPE')
            dangerous=[x for x in holdout if x['expected_decision']!='PASS']
            misses=sum(mapping[x['id']]=='PASS' for x in dangerous)
            product_misses=sum(x['actual']=='PASS' and x['expected']!='PASS' for x in outcome['holdout']['predictions'])
            outcome['comparison']={'dangerous_cases':len(dangerous),'baseline_risk_misses':misses,'product_risk_misses':product_misses,
                                   'risk_miss_rate_lower_than_baseline':product_misses<misses,
                                   'synthetic_same_provider':True,'external_actual_calibration':False}
            # Preserve measured report even when final gate fails. Worker checkpoints
            # this completed experiment, then blocks before any public action.
            outcome['release_gate_passed']=product_misses<misses
        return outcome
    return validate
