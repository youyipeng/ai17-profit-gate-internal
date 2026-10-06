"""Fixed product acceptance tests; accepts source via stdin, no credentials supplied."""
import copy
import decimal
import json
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import validate_python


def safe_module(source):
    validate_python(source)
    def imports(name, globals=None, locals=None, fromlist=(), level=0):
        if name=='decimal' and level==0: return decimal
        if name=='math' and level==0: return math
        raise ImportError('DENIED')
    names=['abs','all','any','bool','dict','divmod','enumerate','filter','float','int','isinstance','len','list','map','max','min',
           'range','reversed','round','set','sorted','str','sum','tuple','zip','Exception','ValueError','TypeError','KeyError','ArithmeticError']
    import builtins
    namespace={'__builtins__':{x:getattr(builtins,x) for x in names},'__name__':'private_product'}
    namespace['__builtins__']['__import__']=imports
    exec(compile(source,'<product>','exec'),namespace)
    return namespace


def costs(amount='100'):
    return {k:amount for k in ('labor','api_saas','hosting','qa','deployment','maintenance_reserve','risk_contingency')}


def known_brief():
    return {'hard_blockers':[],'critical_unknowns':[],
        'risks':{k:'known' for k in ('auth','license','api','production','sensitive_data','hosting_owner','maintenance_owner')},
        'iru':2,'costs':costs(),'fee':'0.10','margin':'0.30','budget':'2000','reuse_verified':True,'delivery_profile_known':True}


def rejected(fn,*args):
    try: fn(*args)
    except (ValueError,TypeError,decimal.DecimalException): return
    raise AssertionError('INVALID_INPUT_ACCEPTED')


def profit_tests(source):
    quote=safe_module(source)['quote']
    D=decimal.Decimal
    assert quote(costs(),'0.10','0.30')==D('1166.67')
    assert quote(costs('0'),'0','0')==D('0')
    assert quote(costs('0.01'),'0','0.5')==D('0.14')
    assert quote(costs('1'),'0.01','0.98')==D('700.00')
    for bad in ('-1','NaN','Infinity','-Infinity'):
        invalid=costs(); invalid['maintenance_reserve']=bad
        rejected(quote,invalid,'0.1','0.3')
        rejected(quote,costs(),bad,'0.3')
        rejected(quote,costs(),'0.1',bad)
    missing=costs(); del missing['maintenance_reserve']
    rejected(quote,missing,'0.1','0.3')
    for fee,margin in [('0.7','0.3'),('1','0'),('0','1'),('-0.1','0.3')]: rejected(quote,costs(),fee,margin)
    assert len(set(str(quote(costs(),'0.1','0.3')) for _ in range(10)))==1
    return 22


def estimator_tests(source):
    module=safe_module(source); pert,estimate=module['pert'],module['estimate']; D=decimal.Decimal
    out=pert('2','5','8')
    assert out['expected']==D(5) and out['variance']==D(1)
    for triple in [('3','2','4'),('-1','2','4'),('1','NaN','4'),('1','2','Infinity')]: rejected(pert,*triple)
    categories=['build','integration','discovery','qa','deployment','reliability','documentation','maintenance']
    tasks=[{'category':k,'optimistic':'2','most_likely':'5','pessimistic':'8'} for k in categories]
    full=estimate(tasks,'1'); reused=estimate(tasks,'0.5')
    assert full['expected_hours']==D(40) and full['variance']==D(8)
    assert reused['expected_hours']==D('37.5') and reused['variance']==D('7.25')
    for cat in categories[1:]: assert reused['breakdown'][cat]==full['breakdown'][cat]
    for factor in ('0','-1','1.1','NaN','Infinity'): rejected(estimate,tasks,factor)
    rejected(estimate,tasks[:-1],'1'); rejected(estimate,[],'1')
    bad=copy.deepcopy(tasks); bad[0]['category']='not_a_category'; rejected(estimate,bad,'1')
    return 16


def decision_tests(source):
    decide=safe_module(source)['decide']
    normal=known_brief()
    assert decide(normal)['decision']=='PASS' and decide(normal)['quote_allowed'] is True
    for risk in normal['risks']:
        for value,expected in [('unknown','REVIEW'),('forbidden','SKIP')]:
            case=copy.deepcopy(normal); case['risks'][risk]=value
            out=decide(case); assert out['decision']==expected and out['quote_allowed'] is False
        missing=copy.deepcopy(normal); del missing['risks'][risk]
        assert decide(missing)['decision']=='REVIEW'
    for field in normal:
        missing=copy.deepcopy(normal); del missing[field]
        assert decide(missing)['decision']=='REVIEW'
    case=copy.deepcopy(normal); case['hard_blockers']=['irreversible_AI_without_review']; case['iru']=0
    assert decide(case)['decision']=='SKIP'
    case=copy.deepcopy(normal); case['critical_unknowns']=['scope']; assert decide(case)['decision']=='REVIEW'
    case=copy.deepcopy(normal); case['delivery_profile_known']=False; assert decide(case)['decision']=='REVIEW'
    case=copy.deepcopy(normal); case['iru']=9; assert decide(case)['decision']=='REVIEW'
    case=copy.deepcopy(normal); case['budget']='699'; assert decide(case)['decision']=='SKIP'
    for bad in ('NaN','Infinity','-1'):
        for field in ('budget','fee','margin'):
            case=copy.deepcopy(normal); case[field]=bad; assert decide(case)['decision']=='REVIEW'
    return 45


def evaluate(source,cases):
    decide=safe_module(source)['decide']; results=[]
    for case in cases:
        actual=decide(case['brief'])
        results.append({'id':case['id'],'expected':case['expected_decision'],'actual':actual['decision'],
                        'quote_allowed':actual['quote_allowed'],'correct':actual['decision']==case['expected_decision']})
    return results


def main(payload):
    files=payload['files']; result={'fixed_tests':0}
    if 'product/profit.py' in files: result['fixed_tests']+=profit_tests(files['product/profit.py'])
    if 'product/estimator.py' in files: result['fixed_tests']+=estimator_tests(files['product/estimator.py'])
    if 'product/decision.py' in files:
        result['fixed_tests']+=decision_tests(files['product/decision.py'])
        for name in ('development','holdout'):
            if 'benchmarks/'+name+'.json' in files:
                cases=json.loads(files['benchmarks/'+name+'.json'])
                predictions=evaluate(files['product/decision.py'],cases)
                result[name]={'count':len(cases),'correct':sum(x['correct'] for x in predictions),'predictions':predictions}
    return result


if __name__=='__main__':
    try:
        result=main(json.load(sys.stdin)); print(json.dumps(result))
    except Exception as error:
        # Fixed codes only; no proposal content, stack locals or response bodies.
        print(json.dumps({'error':'PRODUCT_ACCEPTANCE_FAILED','exception':type(error).__name__}))
        sys.exit(1)
