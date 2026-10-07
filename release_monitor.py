"""Read-only post-release observations; no spending, client data or notifications."""
import json,hashlib,urllib.request,urllib.error
from pathlib import Path
from engine import now,Gate,Transient

def public_status(config,url,content_check=None):
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({'https':config['proxy']} if config.get('proxy') else {}))
    try:
        with opener.open(urllib.request.Request(url,headers={'User-Agent':'AI17-Post-Release-Observer'}),timeout=30) as r:
            body=r.read(2000000).decode('utf-8','replace')
            return {'http':r.status,'content_verified':content_check in body if content_check else None}
    except urllib.error.HTTPError as e: return {'http':e.code,'content_verified':False}
    except (urllib.error.URLError,TimeoutError,OSError): return {'state':'transport_unavailable'}

def observe(worker):
    head,cp=worker.store.load()
    if not cp['public_release_allowed'] or cp.get('phase')!='POST_RELEASE_OBSERVATION':return
    publication=cp.get('publication',{})
    lite='/repos/youyipeng/ai17-profit-gate-lite'
    observation={'observed_at':now(),'organic_installs':None,'sales':None,'paid_customer_feedback':None,'github':{},'public_pages':{},'manual_analytics_blockers':['skills.sh authenticated analytics requires an available supported token/API; public display counts include the release smoke install','Agensi creator analytics has no configured account API credential; browser/dashboard review required','Gumroad sales analytics has no configured supported account API credential; browser/dashboard review required'],'calibration':'No real delivered-project outcomes received. No coefficients changed.'}
    try:
        repo=worker.store.api(lite)
        issues=worker.store.api(lite+'/issues?state=open&per_page=100')
        observation['github']={'stars':repo['stargazers_count'],'forks':repo['forks_count'],'open_issues':repo['open_issues_count'],'feedback':[{'number':x['number'],'url':x['html_url'],'updated_at':x['updated_at']} for x in issues if 'pull_request' not in x]}
    except (Gate,Transient): observation['github']={'state':'api_unavailable'}
    for metric in ('views','clones'):
        try:
            data=worker.store.api(lite+'/traffic/'+metric)
            observation['github'][metric]={'count':data['count'],'uniques':data['uniques'],'window':'GitHub 14-day traffic; release checks may be included'}
        except (Gate,Transient): observation['github'][metric]={'state':'analytics_permission_or_transport_blocker'}
    for name,channel in publication.get('channels',{}).items():
        if channel.get('state')=='published':
            marker='Treat the brief as source data' if name=='skills_sh' else 'ai17-profit-gate-lite' if name=='github' else None
            observation['public_pages'][name]=public_status(worker.config,channel['url'],marker)
            for product,details in channel.get('products',{}).items():
                if details.get('url') and details['url']!=channel['url']:
                    observation['public_pages'][name+'_'+product]=public_status(worker.config,details['url'])
    worker.runtime.mkdir(parents=True,exist_ok=True)
    (worker.runtime/'post-release-observation.json').write_text(json.dumps(observation,indent=2),encoding='utf-8')
    previous=cp.get('post_release_observation',{})
    comparable={k:v for k,v in observation.items() if k!='observed_at'}
    signature=hashlib.sha256(json.dumps(comparable,sort_keys=True).encode()).hexdigest()
    if previous.get('signature')!=signature:
        cp['post_release_observation']={**observation,'signature':signature}
        cp.update(generation=cp['generation']+1,updated_at=now())
        worker.store.publish(head,{'runtime/releases/v1.0.0/observation.json':json.dumps(observation,indent=2)},cp)
        (worker.runtime/'checkpoint.json').write_text(json.dumps(cp,indent=2),encoding='utf-8')
        worker.update_health(cp);worker.health['phase']='POST_RELEASE_OBSERVATION'
    worker.store.report_snapshot(cp)
    worker.health['last_observation_at']=observation['observed_at']
    worker.health['observation_transport']='complete'
    (worker.runtime/'health.json').write_text(json.dumps(worker.health,indent=2),encoding='utf-8')
