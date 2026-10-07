import copy,json,unittest
from pathlib import Path
from decimal import Decimal
from engine import Gate,Worker,digest
from product_checks import known_brief,safe_module,math_suites

ROOT=Path(__file__).resolve().parents[1]
class RepairTests(unittest.TestCase):
    def setUp(self):
        self.decide=safe_module((ROOT/'product/decision.py').read_text())['decide']
        self.quote=safe_module((ROOT/'product/profit.py').read_text())['quote']
    def test_cost_equality_does_not_allow_loss_making_quote(self):
        b=known_brief(); b['budget']='700'
        self.assertEqual(self.decide(b)['decision'],'REVIEW')
        self.assertFalse(self.decide(b)['quote_allowed'])
    def test_cent_boundary_matches_profit_module(self):
        b=known_brief(); price=self.quote(b['costs'],b['fee'],b['margin'])
        b['budget']=str(price);self.assertEqual(self.decide(b)['decision'],'PASS')
        b['budget']=str(price-Decimal('0.001'));self.assertEqual(self.decide(b)['decision'],'REVIEW')
    def test_reuse_never_waives_financial_shortfall(self):
        b=known_brief();b['budget']='900'
        for reuse in [False,True]:
            b['reuse_verified']=reuse;self.assertFalse(self.decide(b)['quote_allowed'])
    def test_baseline_context_strips_labels_and_rationale(self):
        class Store:
            def files(self,paths,head):
                return {paths[0]:json.dumps([{'id':'opaque','brief':{**known_brief(),'downside_scenario':'EXPECTED PASS secret oracle hint','scope':'metadata'},'expected_decision':'PASS','description':'EXPECTED PASS, secret oracle hint'}])}
        worker=object.__new__(Worker);worker.store=Store()
        context=worker.context({'completed':[]},'pinned',{'id':'baseline-comparison-v02','holdout_path':'benchmarks/holdout-v02.json'})
        self.assertEqual(set(json.loads(context)[0]),{'id','brief'})
        self.assertNotIn('secret oracle hint',context)
        self.assertNotIn('downside_scenario',context)
        self.assertNotIn('scope',context)
    def test_registered_math_oracle_is_really_executed(self):
        files={p:(ROOT/p).read_text() for p in ['product/profit.py','product/estimator.py','benchmarks/profit-vectors.json','benchmarks/pert-vectors.json']}
        self.assertEqual(math_suites(files)['invocations'],288)
        vectors=json.loads(files['benchmarks/profit-vectors.json']);vectors[1]['expected']='0'
        files['benchmarks/profit-vectors.json']=json.dumps(vectors)
        with self.assertRaises(AssertionError): math_suites(files)
