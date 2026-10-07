import json,os,subprocess,time,hashlib,sys
from pathlib import Path
from datetime import datetime,timezone
CONFIG_PATH=Path(os.environ.get('AI17_RUNTIME_CONFIG',str(Path.cwd()/'.runtime/config.json')))
CONFIG=json.loads(CONFIG_PATH.read_text(encoding='utf-8-sig'))
def sha(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()
def now():return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
def infer(name,prompt):
 folder=Path('work/inference')/name;folder.mkdir(parents=True,exist_ok=True)
 result=folder/'result.json';out=folder/'answer.txt';empty=folder/'empty';empty.mkdir(exist_ok=True)
 if result.exists():return json.loads(result.read_text(encoding='utf-8'))
 # Generic transport schema does not disclose gold fields to other roles.
 schema={'type':'object','properties':{'payload':{'type':'string'}},'required':['payload'],'additionalProperties':False}
 (folder/'schema.json').write_text(json.dumps(schema),encoding='utf-8');(folder/'prompt.txt').write_text(prompt,encoding='utf-8')
 prompt+='\nReturn the requested JSON serialized inside the payload string in the transport schema. No Markdown fences.'
 allowed={'PATH','SYSTEMROOT','WINDIR','USERPROFILE','HOMEDRIVE','HOMEPATH','APPDATA','LOCALAPPDATA','TEMP','TMP','PATHEXT'}
 env={k:v for k,v in os.environ.items() if k.upper() in allowed};env['PYTHONIOENCODING']='utf-8'
 if CONFIG.get('proxy'):env.update(HTTPS_PROXY=CONFIG['proxy'],HTTP_PROXY=CONFIG['proxy'],NO_PROXY='localhost,127.0.0.1')
 args=[CONFIG['codex_binary'],'exec','--ignore-user-config','--ignore-rules','--ephemeral','--skip-git-repo-check','-C',str(empty.resolve()),'-s','read-only','--json','--color','never','--output-schema',str((folder/'schema.json').resolve()),'-o',str(out.resolve()),'-c','approval_policy="never"','-c','mcp_servers={}','-c','web_search="disabled"']
 for feature in ('apps','plugins','shell_tool','unified_exec','multi_agent','browser_use','computer_use','image_generation','view_image','workspace_dependencies','skill_search','sleep_tool'):args+=['-c','features.'+feature+'=false']
 args+=['-'];started=now();print(json.dumps({'started':name,'at':started,'prompt_sha256':sha(prompt)}),flush=True)
 with (folder/'events.jsonl').open('w',encoding='utf-8') as log,(folder/'diagnostic.log').open('w',encoding='utf-8') as err:
  proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=log,stderr=err,env=env,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
  proc.stdin.write(prompt.encode());proc.stdin.close();deadline=time.monotonic()+900
  while proc.poll() is None:
   if time.monotonic()>deadline:
    subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True);raise RuntimeError('MODEL_TIMEOUT '+name)
   time.sleep(1)
 if proc.returncode:raise RuntimeError('MODEL_FAILED '+name)
 response=json.loads(out.read_text(encoding='utf-8'));payload=json.loads(response['payload'])
 events=[json.loads(line) for line in (folder/'events.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
 tooltypes=[e['item'].get('type') for e in events if e.get('type') in ('item.started','item.completed') and e.get('item',{}).get('type') in ('command_execution','mcp_tool_call','web_search','tool_call')]
 assert not tooltypes,'TOOL_ISOLATION_FAILED'
 receipt={'started_at':started,'finished_at':now(),'prompt_sha256':sha(prompt),'output_sha256':sha(json.dumps(payload,sort_keys=True)),'model_events':[{k:e.get(k) for k in ('type','model','usage')} for e in events if e.get('type') in ('thread.started','turn.completed')],'tool_events':tooltypes,'inference_context':'fresh empty directory; tools/MCP/apps/plugins/web disabled; explicit prompt only; no gold or predictions except for scorer role'}
 (folder/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');result.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'finished':name,'at':receipt['finished_at']}),flush=True);return payload
