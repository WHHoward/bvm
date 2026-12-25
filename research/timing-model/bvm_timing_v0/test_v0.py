import copy
import random
import unittest

from .model import simulate, route, parameters, masks, N, L, H
from .history import load, configuration, build_lut, lookup
from .validation import Validation, series


def run(initial,*stamps,**kw):
    return simulate(dict(initial=initial, injections=[dict(bit=0,branch='Data',ps=x) for x in stamps],**kw))


class Unit(unittest.TestCase):
    def test_toggle_and_carry(self):
        self.assertEqual(run(0,0)['summary']['ideal_result'],1)
        self.assertEqual(run(1,0)['summary']['ideal_result'],2)
        self.assertEqual(series(run(1,0),'CARRY_GENERATED',0),[11.7])

    def test_trains(self):
        for n in (2,3,4,6,8):
            for s in (0,1):
                r=run(s,*range(n))
                self.assertEqual(r['summary']['ideal_result'],n+s)
                self.assertEqual(len(series(r,'CARRY_GENERATED',0)),(n+s)//2)

    def test_overflow(self):
        r=run(1023,0)
        self.assertEqual((r['summary']['ideal_result'],r['summary']['overflow_count']),(0,1))
        self.assertEqual(len(series(r,'OVERFLOW',9)),1)
        self.assertEqual(len(r['state_trace']),10)

    def test_zero(self):
        s=run(37,count_ps=4)['summary']
        self.assertEqual((s['ideal_result'],s['ready_ps'],s['last_j1_ps']),(37,4,None))

    def test_depths(self):
        p=parameters()
        for n in p['allowed_sjtl_depths']:
            r=run(1,0,width=2,carry_depths=[n])
            self.assertAlmostEqual(series(r,'CARRY_CB_ARRIVAL',1)[0],11.7+route(n,p))
        for n in (0,-1,3,'jtl2'):
            self.assertEqual(run(1,0,width=2,carry_depths=[n])['summary']['status'],'UNKNOWN')

    def test_ties_and_inversion(self):
        c=dict(initial=1,injections=[dict(bit=0,branch=k,ps=13) for k in ['Carry','Shift']])
        r=simulate(c)
        self.assertEqual(r,simulate(c))
        self.assertTrue(r['collisions'][0]['inverted'])
        self.assertEqual(r['summary']['ideal_result'],3)
        self.assertEqual(r['summary']['physical_result_prediction'],'UNKNOWN')
        self.assertEqual([x['branch'] for x in r['state_trace'][:2]],['Carry','Shift'])

    def test_intervals(self):
        c=dict(injections=[dict(bit=0,branch=k,ps=t,error_ps=3) for k,t in [('Carry',2),('Data',7)]])
        q=simulate(c)['collisions'][0]
        self.assertEqual((q['gap_min_ps'],q['order']),(0,'ORDER_UNCERTAIN'))
        self.assertEqual(simulate(dict(c,mode='nominal'))['collisions'][0]['gap_min_ps'],5)
        for e in simulate(c)['events']:
            self.assertLessEqual(e[L],e[N])
            self.assertLessEqual(e[N],e[H])

    def test_same_branch(self):
        self.assertEqual(run(0,1,15)['collisions'][0]['calibration'],'SAME_CB_UNCALIBRATED')
        r=simulate(dict(width=1,carry_depths=[],loads=['DIRECT'],pwl={'Direct':[0,4]}))
        self.assertEqual(r['collisions'][0]['class'],'no_cb')

    def test_loads(self):
        for name,fan,time in [('CT15',3,5.7),('CT16',2,3.7),('CT17',2,3.8)]:
            r=run(1,0,width=1,carry_depths=[],loads=[name],cb_counts=[fan])
            self.assertEqual(series(r,'T1_INPUT',0),[time])

    def test_read_guard(self):
        r=run(0,100,guard_ps=10,controls=dict(read=101,shift=110))
        self.assertAlmostEqual(r['summary']['read_margin_ps'],7.1)
        self.assertIn('shift_BEFORE_PRIOR_COMPLETION',r['summary']['timing_risk'])

    def test_missing(self):
        p=parameters()
        del p['array']['lut']['1000']
        self.assertEqual(simulate(dict(weights=[1,0,0,0],row_mask='1111'),p)['summary']['status'],'UNKNOWN')
        del p['params']['CT15']
        self.assertEqual(simulate(dict(injections=[dict(bit=0,ps=0,branch='Data')]),p)['summary']['status'],'UNKNOWN')

    def test_all_masks(self):
        for k in range(16):
            mask=format(k,'04b')
            cfg=dict(weights=[[1,0,0,0]]*4,row_mask=mask)
            self.assertEqual(masks(cfg['weights'],mask)[0],mask)
            self.assertEqual(simulate(cfg)['summary']['ideal_result'],mask.count('1'))

    def test_random_integer(self):
        rng=random.Random(1024)
        for _ in range(1000):
            w=[rng.randrange(16) for j in range(4)]
            s=rng.randrange(1024)
            mask=format(rng.randrange(16),'04b')
            r=simulate(dict(initial=s,weights=w,row_mask=mask))
            expected=s+sum(v for v,b in zip(w,mask) if b=='1')
            self.assertEqual(expected,r['summary']['ideal_result']+1024*r['summary']['overflow_count'])

    def test_reducer(self):
        g=load()['networks']['A1_T1_REDUCER_11B/Reducer']
        for a,b in [(511,513),(900,900),(0,0),(207,900),(1023,1023)]:
            pulses=[dict(bit=i,ps=400*j,branch='AB'[j]) for j,num in enumerate((a,b))
                    for i in range(10) if (num>>i)&1]
            self.assertEqual(simulate(dict(g,injections=pulses))['summary']['ideal_result'],a+b)


class History(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load()
        cls.p=parameters()
        cls.v=Validation(cls.data,cls.p)
        cls.v.array()
        cls.v.ct()
        cls.v.full()

    def case(self,c,t):
        return next(x for x in self.data['counts'] if x['case'].startswith(c) and x['source']==t and x['module']=='B')

    def test_no_leak(self):
        x=copy.deepcopy(self.case('TS07',800))
        a,b=[configuration(self.data,x,m) for m in 'AB']
        x.update(carry=None,j1=None,observed=-1,established=None)
        self.assertEqual(a,configuration(self.data,x,'A'))
        x['columns'][0]['times']=[42]
        self.assertEqual(b,configuration(self.data,x,'B'))

    def test_lut(self):
        self.assertEqual([r['covered'] for r in self.v.cover],[84,94,192])
        table=self.v.luts['joint_backtest']['table']
        for mask,values in self.p['array']['lut'].items():
            self.assertEqual(lookup(table,'J1221+0',mask),values)
        self.assertEqual(lookup(table,'unseen','1111'),'UNKNOWN')
        bad=dict(self.case('TS07',800)['columns'][0],area=0)
        self.assertEqual(len(build_lut([bad])[1]),1)

    def test_local(self):
        self.assertEqual(len(self.v.local),104)
        self.assertEqual([len(self.v.groups['CT14',q]) for q in
                         ('source_to_J1_B1','source_to_J11_B1','source_to_J11_B2')],[84,42,18])

    def test_800(self):
        for k,pred,actual,gap in [('A5_LONG10',840.83,837.71,5.43),('TS07',842.63,840.05,7.77)]:
            z=next(x for x in self.v.bits if x['case'].startswith(k) and x['source']==800
                   and x['suite']=='Mode_A' and x['bit']==1)
            self.assertEqual((z['carry'],z['reference_carry'],z['reference_gap_ps']),([pred],[actual],gap))
            self.assertFalse(z['nominal8'])
            self.assertTrue(z['interval8'])

    def test_long_chain(self):
        x=self.case('TS07',1880)
        s=simulate(configuration(self.data,x,'A'))['summary']
        self.assertEqual((s['ideal_result'],s['last_j1_ps'],s['ready_ps'],x['established']),
                         (513,2055.71,2060.71,2052.03))

    def test_complete(self):
        self.assertEqual(len(self.v.counts),480)
        self.assertEqual(sum(not r['history_matches'] for r in self.v.counts),18)
        self.assertEqual(sum(not r['local_matches'] for r in self.v.counts),8)


if __name__=='__main__':
    unittest.main()
