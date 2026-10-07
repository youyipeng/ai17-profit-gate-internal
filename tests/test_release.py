import copy,tempfile,unittest,json
from pathlib import Path
from engine import Gate,Worker,validate_checkpoint,initial_checkpoint
from test_engine import MemoryStore,Model

class ReleaseTests(unittest.TestCase):
    def ready(self):
        cp=initial_checkpoint();cp.update(next_step=1,public_release_allowed=True,
            completed=[{'id':'final','hashes':{'specs/final.md':'a'*64},'validation':{'release_gate_passed':True}}],
            release_authorization={'approved':True,'source':'explicit_user_request'})
        return cp
    def test_approval_and_gate_both_required(self):
        cp=self.ready();validate_checkpoint(cp)
        for field in ('release_authorization','completed'):
            bad=copy.deepcopy(cp);bad[field]={} if field=='release_authorization' else []
            with self.assertRaises(Gate):validate_checkpoint(bad)
        bad=copy.deepcopy(cp);bad['completed'][0]['validation']['release_gate_passed']=False
        with self.assertRaises(Gate):validate_checkpoint(bad)
    def test_terminal_observation_does_not_infer_or_reblock(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=MemoryStore();model=Model();store.cp=self.ready()
            worker=Worker({},Path(tmp),Path(__file__).resolve().parents[1],store,model)
            worker.plan=[{'id':'final','paths':['specs/final.md']}]
            try:
                self.assertFalse(worker.one())
                self.assertEqual(store.cp['phase'],'POST_RELEASE_OBSERVATION')
                self.assertIsNone(store.cp['blocker'])
                self.assertEqual(model.calls,[])
                generation=store.cp['generation'];self.assertFalse(worker.one())
                self.assertEqual(store.cp['generation'],generation)
            finally:worker.journal.db.close()
