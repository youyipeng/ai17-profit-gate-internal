"""Local report runner. No model, network or credential access."""
import argparse,json,decimal
from pathlib import Path
from decision import decide
from profit import quote,COST_KEYS
from estimator import estimate

def report(data):
    if not isinstance(data,dict): raise ValueError('Input must be an object')
    brief=data.get('brief',{})
    result=decide(brief)
    units_known=isinstance(data.get('currency'),str) and bool(data['currency'].strip()) and isinstance(data.get('cost_horizon'),str) and bool(data['cost_horizon'].strip())
    if result['decision']=='PASS' and not units_known:
        result={'decision':'REVIEW','quote_allowed':False,'reasons':['Explicit currency and cost horizon required']}
    output={'edition':'Pro','version':'1.0.0','currency':data.get('currency'),'cost_horizon':data.get('cost_horizon'),**result,'minimum_safe_quote':None,'delivery':None,'scenarios':{},'notes':[]}
    if result['quote_allowed']:
        output['minimum_safe_quote']=str(quote(brief['costs'],brief['fee'],brief['margin']))
    if data.get('tasks') is not None:
        try: output['delivery']=estimate(data['tasks'],data.get('build_factor'))
        except (ValueError,decimal.DecimalException) as e:
            output.update(decision='REVIEW',quote_allowed=False,minimum_safe_quote=None)
            output['reasons'].append('Delivery inputs invalid: '+str(e))
    else: output['notes'].append('Task-level delivery estimate unavailable; not treated as zero')
    if output['quote_allowed'] and data.get('scenarios'):
        if not isinstance(data['scenarios'],dict): raise ValueError('scenarios must be an object')
        for name,scenario in data['scenarios'].items():
            if name not in ('best','expected','downside'): raise ValueError('Unknown scenario')
            try:
                minimum=quote(scenario['costs'],brief['fee'],brief['margin'])
                cost=sum((decimal.Decimal(scenario['costs'][k]) for k in COST_KEYS),decimal.Decimal('0'))
                row={'minimum_safe_quote':str(minimum),'delivery_cost':str(cost),'actual_margin_at_supplied_quote':None}
                if scenario.get('quote') is not None:
                    q=decimal.Decimal(scenario['quote'])
                    if not q.is_finite() or q<=0: raise ValueError('Scenario quote must be finite and positive')
                    with decimal.localcontext() as ctx:
                        ctx.prec=80
                        row['actual_margin_at_supplied_quote']=str((q*(1-decimal.Decimal(brief['fee']))-cost)/q)
                output['scenarios'][name]=row
            except (KeyError,TypeError,ValueError,decimal.DecimalException):
                output['scenarios'][name]={'unavailable':'Missing or invalid evidenced scenario inputs'}
    output['next_actions']=(output['reasons'][:3] if output['decision']!='PASS' else ['Verify the source evidence remains current','Confirm acceptance and downside assumptions with the client','Record actual delivery outcomes after execution'])
    return output

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('input');args=parser.parse_args()
    try: result=report(json.loads(Path(args.input).read_text(encoding='utf-8-sig')))
    except (ValueError,OSError) as e: parser.exit(2,'Invalid input: '+str(e)+'\n')
    print(json.dumps(result,default=str,ensure_ascii=False,indent=2))
