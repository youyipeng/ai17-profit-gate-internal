import copy
import json
import tempfile
import unittest
from pathlib import Path
from engine import digest, Worker, Gate, Transient, ProcessLock, initial_checkpoint, proposal_files, validate_checkpoint, validate_python


class MemoryStore:
    def __init__(self):
        self.cp=initial_checkpoint(); self.artifacts={}; self.head='initial'; self.ambiguous=False
    def load(self): return self.head,copy.deepcopy(self.cp)
    def files(self,paths,head): return {p:self.artifacts.get(p,'frozen-source') for p in paths}
    def publish(self,head,files,cp):
        if head!=self.head: raise Transient('CONFLICT')
        self.artifacts.update(files); self.cp=copy.deepcopy(cp); self.head=str(cp['generation'])
        if self.ambiguous: self.ambiguous=False; raise Transient('LOST_REPLY')
        return self.head
    def report_snapshot(self,cp): pass


class Model:
    def __init__(self,blocked=False): self.calls=[]; self.blocked=blocked
    def execute(self,step,context,repair=None):
        self.calls.append(step['id'])
        if self.blocked: return {'status':'BLOCKED','gate':'MISSING_INPUT','summary':'','files':[]}
        return {'status':'SUCCESS','gate':'NONE','summary':'fixture',
            'files':[{'path':p,'content':'artifact'} for p in step['paths']]}


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.store=MemoryStore(); self.model=Model()
        self.worker=Worker({},Path(self.tmp.name),Path(__file__).resolve().parents[1],self.store,self.model)
        self.addCleanup(self.worker.journal.db.close)
        self.worker.plan=[{'id':'first','paths':['specs/first.md']},{'id':'second','paths':['specs/second.md']},{'id':'third','paths':['specs/third.md']}]
    def test_two_successes_continue_without_user_input(self):
        self.worker.run(maximum=2)
        self.assertEqual(self.model.calls,['first','second'])
        self.assertEqual(self.store.cp['next_step'],2)
        self.assertEqual(len(self.store.cp['completed']),2)
    def test_recovery_after_remote_success_local_ack_lost(self):
        self.store.ambiguous=True
        with self.assertRaises(Transient): self.worker.one()
        recovered=Worker({},Path(self.tmp.name),self.worker.root,self.store,self.model)
        self.addCleanup(recovered.journal.db.close)
        recovered.plan=self.worker.plan
        recovered.one()
        self.assertEqual(self.model.calls,['first','second'])
        self.assertEqual([x['id'] for x in self.store.cp['completed']],['first','second'])
    def test_prepared_result_survives_validation_restart(self):
        def fail(*a): raise Gate('PRODUCT_UNSAFE_CODE')
        self.worker.validator=fail
        with self.assertRaises(Gate): self.worker.one()
        self.worker.validator=None
        self.worker.one()
        self.assertEqual(self.model.calls,['first'])
    def test_blocked_has_no_inference_and_explicit_resume(self):
        self.worker.block('MISSING_INPUT'); self.worker.run()
        self.assertEqual(self.model.calls,[])
        self.worker.one(resume=True); self.worker.one()
        self.assertEqual(self.model.calls,['first'])
    def test_model_gate_never_publishes_fake_success(self):
        self.model.blocked=True; self.worker.run()
        self.assertEqual(self.store.cp['status'],'BLOCKED')
        self.assertEqual(self.store.cp['next_step'],0)
        self.assertEqual(self.store.cp['blocker'],'MISSING_INPUT')
    def test_stop_marker_prevents_next_step(self):
        (Path(self.tmp.name)/'STOP').touch(); self.worker.run()
        self.assertEqual(self.model.calls,[])
    def test_duplicate_worker_lock_is_rejected(self):
        path=Path(self.tmp.name)/'lock'
        with ProcessLock(path):
            with self.assertRaises(Gate):
                with ProcessLock(path): pass
    def test_hash_tampering_stops_before_model_call(self):
        self.worker.one(); self.store.artifacts['specs/first.md']='changed'
        with self.assertRaisesRegex(Gate,'ARTIFACT_HASH_MISMATCH'): self.worker.one()
        self.assertEqual(self.model.calls,['first'])
    def test_corrupt_checkpoint_never_resets(self):
        cp=initial_checkpoint(); cp['next_step']=2
        with self.assertRaises(Gate): validate_checkpoint(cp)
    def test_path_escape_and_secret_rejected(self):
        step=self.worker.plan[0]
        for path,content in [('../../auth.json','bad'),('specs/first.md','ghp_'+'a'*30)]:
            with self.assertRaises(Gate): proposal_files(step,{'status':'SUCCESS','gate':'NONE','files':[{'path':path,'content':content}]})
    def test_product_code_cannot_read_files_or_introspect(self):
        for text in ["from os import environ", "open('auth.json')", "def f():\n return (1).__class__", "x = __import__('os')", "def f():\n return getattr(1, 'secret')"]:
            with self.assertRaises(Gate): validate_python(text)
    def test_public_release_is_never_automatic(self):
        self.worker.run(maximum=3); self.worker.one()
        self.assertEqual(self.store.cp['blocker'],'BENCHMARK_GATE_FAILED_BASELINE')
        self.assertFalse(self.store.cp['public_release_allowed'])
    def test_resolved_model_gate_retries_once(self):
        self.model.blocked=True; self.worker.run()
        self.model.blocked=False; self.worker.one(resume=True); self.worker.one()
        self.assertEqual(self.model.calls,['first','first'])
        self.assertEqual(self.store.cp['next_step'],1)
    def test_failed_comparison_is_preserved_but_not_completed(self):
        self.worker.validator=lambda *a:{'release_gate_passed':False,'comparison':{'baseline_risk_misses':0}}
        self.assertFalse(self.worker.one())
        self.assertEqual(self.store.cp['next_step'],0)
        self.assertEqual(self.store.cp['completed'],[])
        self.assertEqual(len(self.store.cp['experiments']),1)
        self.assertEqual(self.store.cp['blocker'],'BENCHMARK_GATE_FAILED_BASELINE')

    def test_repeated_failed_comparison_reuses_and_deduplicates(self):
        self.worker.validator=lambda *a:{'release_gate_passed':False}
        self.worker.one();self.worker.one(resume=True);self.worker.one()
        self.assertEqual(len(self.store.cp['experiments']),1)
        self.assertEqual(self.model.calls,['first'])
        self.assertEqual(self.store.cp['completed'],[])

    def test_frozen_failed_baseline_is_not_resampled_after_cache_loss(self):
        brief={'risks':{'auth':'unknown'}}
        holdout=json.dumps([{'id':'opaque','brief':brief,'expected_decision':'REVIEW','description':'oracle'}])
        path='benchmarks/holdout-test.json'
        self.store.artifacts[path]=holdout
        self.store.cp['frozen_holdouts']={'holdout-test':{'hashes':{path:digest(holdout)}}}
        self.worker.plan=[{'id':'baseline-comparison-test','paths':['benchmarks/raw-test.json','specs/protocol.md'],'holdout_path':path}]
        def execute(step,context,repair=None):
            self.model.calls.append(step['id'])
            return {'status':'SUCCESS','gate':'NONE','files':[{'path':'benchmarks/raw-test.json','content':'[]'},{'path':'specs/protocol.md','content':'fixture'}]}
        self.model.execute=execute
        self.worker.validator=lambda *a:{'release_gate_passed':False}
        self.worker.one()
        self.worker.journal.db.execute('DELETE FROM prepared');self.worker.journal.db.commit()
        self.worker.one(resume=True);self.worker.one()
        self.assertEqual(self.model.calls,['baseline-comparison-test'])
        self.assertEqual(len(self.store.cp['experiments']),1)
        self.assertEqual(self.store.cp['next_step'],0)

    def test_holdout_is_sealed_remotely_before_validator(self):
        self.worker.plan[0]['seal_before_evaluation']=True
        def validate(step,files,cp,head):
            self.assertIn('runtime/sealed/first.json',self.store.artifacts)
            self.assertEqual(self.store.cp['next_step'],0)
            self.assertEqual(cp['frozen_holdouts']['first']['hashes'],{p:digest(s) for p,s in files.items()})
            return {'accepted':True}
        self.worker.validator=validate
        self.worker.one()
        self.assertEqual(self.store.cp['next_step'],1)

    def test_queue_change_cannot_reuse_wrong_checkpoint(self):
        self.worker.one(); self.worker.plan[0]['id']='different-step'
        with self.assertRaisesRegex(Gate,'CHECKPOINT_PLAN_MISMATCH'): self.worker.one()
        self.assertEqual(self.model.calls,['first'])
    def test_task_url_is_not_mistaken_for_api_secret(self):
        step=self.worker.plan[0]
        result={'status':'SUCCESS','gate':'NONE','files':[{'path':'specs/first.md','content':'https://example.org/automated-task-reminders-and-daily-recaps-for-teams'}]}
        self.assertEqual(list(proposal_files(step,result)),['specs/first.md'])
    def test_decimal_local_context_allowed_but_file_context_forbidden(self):
        validate_python('from decimal import Decimal, localcontext\ndef f():\n with localcontext() as ctx:\n  ctx.prec=40\n  return Decimal("1")')
        validate_python('import decimal\ndef f():\n ctx=decimal.Context(prec=40)\n with decimal.localcontext(ctx):\n  return decimal.Decimal("1")')
        with self.assertRaises(Gate): validate_python('def f():\n with open("auth.json"):\n  return 1')


if __name__=='__main__': unittest.main()
