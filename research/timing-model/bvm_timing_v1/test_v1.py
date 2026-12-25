import unittest
import csv
import copy
from random import Random
from pathlib import Path
from .calibration import snapshot
from bvm_timing_v0.model import simulate,N
from .engine import infer,inputs,completion,gap_interval
from .calibration import P,route,json
from .validation import partitions

OUT=Path(__file__).parent/'results'


def rows(name):
    with (OUT/(name+'.csv')).open() as f:return list(csv.DictReader(f))


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=snapshot()
        cls.v=json.loads((OUT/'parameters_v1_candidate.json').read_text())['models']
        cls.a=cls.v['replay_V1']

    def test_reference(self):
        for x in self.d['counts']:
            for mode in ('A','B'):
                cfg=inputs(x,mode)
                z=infer(cfg,self.v['replay_V0'])
                original=simulate(cfg)
                self.assertEqual([(e['event_type'],e[N]) for e in original['events']],
                                 [(e['event_type'],e[N]) for e in z['res']['events']])
                self.assertEqual(z['res']['summary']['latest_ready_ps'],original['summary']['latest_ready_ps'])

    def test_isolation(self):
        for fold,tr,te,strict in partitions(self.d['counts']):
            if fold=='replay':continue
            self.assertFalse(set(map(id,tr)) & set(map(id,te)))
            for v in ['V0','V1']:
                cal=self.v[fold+'_'+v]
                self.assertEqual(set(cal['training']),{x['case'] for x in tr})
                self.assertTrue(set(cal['training']).isdisjoint({x['case'] for x in te}))
                if strict:
                    for top,lut in cal['lut'].items():
                        self.assertEqual(set(lut),{z['mask'] for x in tr for z in x['columns'] if z['topology']==top})

    def test_no_future_inputs(self):
        x=self.d['counts'][8]
        y=copy.deepcopy(x)
        for k in ['expected','expected_initial','observed','carry','j1','first_pin','established']:y.pop(k)
        for m in 'AB':self.assertEqual(inputs(x,m),inputs(y,m))
        for col in y['columns']:del col['times']
        self.assertEqual(inputs(x,'B'),inputs(y,'B'))

    def test_integer(self):
        rng=Random(604)
        for _ in range(500):
            x=rng.choice(self.d['counts'])
            c=inputs(x,'B')
            c.update(initial=rng.randrange(1024),row_mask=f"{rng.randrange(16):04b}",
                     weights=[rng.randrange(16) for j in range(4)])
            y=infer(c,self.a)['res']['summary']
            self.assertEqual(c['initial']+sum(w for w,m in zip(c['weights'],c['row_mask']) if m=='1'),
                             y['ideal_result']+1024*y['overflow_count'])

    def test_b0_combo_once(self):
        for d in (5,6,9):
            c=dict(initial=1,carry_depths=[d,6,8,1,1,1,1,1,1],injections=[dict(bit=0,ps=2,branch='Data')])
            z=infer(c,self.a)
            self.assertAlmostEqual(z['groups'][1,'Carry'][0][N],2+self.a['coefficients']['B0_combo']+route(d,P))
            self.assertEqual(z['groups'][0,'J1'][0]['evidence_level'],'PROXY')

    def test_high_proxy(self):
        for i in (4,7):
            c=dict(initial=1<<i,injections=[dict(bit=i,ps=5,branch='Carry')])
            z=infer(c,self.a)
            self.assertAlmostEqual(z['groups'][i+1,'Carry'][0][N],5+5.7+6+3.9)

    def test_parent_path(self):
        x=next(x for x in self.d['counts'] if x['case'].startswith('TS07') and x['source']==1880)
        sim=infer(inputs(x,'B'),self.a)
        self.assertEqual(sim['critical']['chain'],[6,8,1,1,1,1,1,1])
        self.assertEqual(sim['critical']['target_bit'],9)
        self.assertEqual(completion(sim,'U2',{})[:2],completion(sim,'U0',{})[:2])
        self.assertEqual(sim['res']['summary']['ideal_result'],513)

    def test_identity(self):
        if not (OUT/'DELAY_DECOMPOSITION.csv').is_file():
            for r in rows('ERROR_COMPONENTS'):
                self.assertLess(abs(float(r['local'])+float(r['upstream'])-float(r['total'])),.00001)
            return
        with (OUT/'DELAY_DECOMPOSITION.csv').open() as f:
            n=0
            for e in csv.DictReader(f):
                if e['pair_status']=='ALIGNED':
                    self.assertAlmostEqual(float(e['local_error'])+float(e['upstream_error']),float(e['cumulative_error']))
                    if e['version']=='V0':
                        self.assertAlmostEqual(float(e['v0']),float(e['estimated_local']))
                    n+=1
            self.assertGreater(n,1000)

    def test_coverage_and_unknown(self):
        for r in rows('RISK_MATRIX'):
            expected=240 if r['fold']=='replay' else 120
            self.assertEqual(sum(int(r[k]) for k in ('correct_no_flag','correct_flag','failure_flag','failure_no_flag','unknown')),expected)
        pairs=[z for z in rows('V0_V1_COMPARISON') if z['fold']=='replay' and z['kind']=='Carry']
        self.assertEqual([int(z['common']) for z in pairs],[665,665])

    def test_signed_intervals(self):
        a={'target_bit':1,N:11}
        b={N:9}
        self.assertEqual(gap_interval(a,b,'Data_Carry','U2',{'gap/Data_Carry/1':[-1,4]})[:2],(-3,2))
        for r in rows('KEY_PAIRS'):
            self.assertLessEqual(float(r['U2_lo']),float(r['predicted']))
            self.assertGreaterEqual(float(r['U2_hi']),float(r['predicted']))


if __name__=='__main__':unittest.main()
