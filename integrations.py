"""Milestone-only Linear outbox; Slack is exclusively owned by hourly reporter."""
import hashlib
import json
import urllib.error
import urllib.request
from engine import Gate, NoRedirect, Transient


def flush_linear(config,key,outbox):
    proxies={'https':config['proxy']} if config.get('proxy') else {}
    opener=urllib.request.build_opener(urllib.request.ProxyHandler(proxies),NoRedirect())
    def query(query,variables):
        req=urllib.request.Request('https://api.linear.app/graphql',data=json.dumps({'query':query,'variables':variables}).encode(),
            headers={'Authorization':key,'Content-Type':'application/json','User-Agent':'AI17-Internal-Worker'})
        try:
            with opener.open(req,timeout=20) as res: value=json.load(res)
        except urllib.error.HTTPError as e:
            if e.code in (401,403): raise Gate('LINEAR_WRITE_PERMISSION') from None
            raise Transient('LINEAR_HTTP') from None
        except (OSError,ValueError,urllib.error.URLError): raise Transient('LINEAR_TRANSPORT') from None
        if value.get('errors'): raise Gate('LINEAR_WRITE_PERMISSION')
        return value['data']
    remaining=[]
    for event in outbox:
        # Fixed UUID based on event key makes ambiguous create replies idempotent;
        # paginated comments reconcile a previous successful write before retry.
        import uuid
        comment_id=str(uuid.uuid5(uuid.NAMESPACE_URL,'https://github.com/'+config['repository']+'/'+event['key']))
        found=False; cursor=None
        while True:
            data=query('query($id:String!,$after:String){issue(id:$id){comments(first:100,after:$after){nodes{id body} pageInfo{hasNextPage endCursor}}}}',{'id':config['linear_issue_id'],'after':cursor})
            page=data['issue']['comments']
            if any(x['id']==comment_id or ('[ai17-milestone:'+event['key']+']') in x['body'] for x in page['nodes']): found=True; break
            if not page['pageInfo']['hasNextPage']: break
            cursor=page['pageInfo']['endCursor']
        if found: continue
        body='AI-17 内部执行里程碑：'+event['step']+'\n\n私有产物与验证：https://github.com/'+config['repository']+'\n\n公开发布仍受 Benchmark Gate 约束。\n\n[ai17-milestone:'+event['key']+']'
        try:
            result=query('mutation($input:CommentCreateInput!){commentCreate(input:$input){success comment{id}}}',
                {'input':{'id':comment_id,'issueId':config['linear_issue_id'],'body':body}})
            if not result['commentCreate']['success']: remaining.append(event)
        except (Gate,Transient): remaining.append(event)
    return remaining
