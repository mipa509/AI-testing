import copy
import json
import math
import unittest
from review import KEY, records, score, matches, unique, valid

# Independent expressions for checking the frozen reference table, in case order.
REFERENCES = [
    lambda B,M,N: B-2*abs(M)/N,
    lambda B,L,ex,ey,N: N/(B-2*ex)/(L-2*ey),
    lambda M,H,h,N: M/N+H*h/N,
    lambda H,N,U,mu: abs(H)/mu/(N-U),
    lambda N,A,M,W: max(N/A+M/W,N/A-M/W),
    lambda f,gm,ga: f/gm,
    lambda n,d: math.pi*d*d*n/4,
    lambda h,c,t,d: h-c-t-d/2,
    lambda V,u,d: V*1000/u/d,
    lambda T,z,d: min(T*z,T*0.95*d)/1000,
    lambda L,P,x: P-P*x/L,
    lambda w,L,EI: 5/384*w*L**4/EI,
    lambda k,dx,dy,s: dx*dy*s/1000*k,
    lambda q,a,b,L,w: q*w*(min(L,b)-max(0,a)),
    lambda m1,m2: m1 if abs(m1)>abs(m2) else m2,
    lambda G,q1,q2,psi: 1.35*G+1.5*max(q1+psi*q2,q2+psi*q1),
    lambda m1,n1,m2,n2: n2 if abs(m2)>abs(m1) else n1,
    lambda N,chi,A,fy,gamma: N*gamma*1000/(chi*A*fy),
    lambda D,R: int(D>R),
    lambda R,D: (R-D)*100/R,
    lambda L,s: math.ceil(L/s)+1,
    lambda c,d1,d2,g: c+d1+g+d2/2,
    lambda x,x0: x/1000+x0/1000,
    lambda n,L,p: n*(L+p)/1000,
    lambda r,t,p: int(t==r and p==1),
]


class Tests(unittest.TestCase):
    def test_tables(self):
        self.assertEqual(len(KEY), 25)
        for (case, key), ref in zip(records(), REFERENCES, strict=True):
            actual, expected = [], []
            for probe in case['probes']:
                env = dict(probe, pi=math.pi, ceil=math.ceil)
                # Execute only the reviewed, bundled snippets. Never execute submissions.
                exec('\n'.join(case['code']), env)
                actual.append(env['out'])
                expected.append(ref(**probe))
            self.assertTrue(matches(actual, key['actual']), case['id'])
            self.assertTrue(matches(expected, key['expected']), case['id'])
            self.assertEqual(matches(actual, expected), key['line']==0, case['id'])

    def test_metrics(self):
        self.assertEqual(score(KEY)['strict_pass'], 25)
        self.assertEqual(score(KEY)['controls'], 7)
        answers = copy.deepcopy(KEY)
        answers['R01']['line'] = 0
        answers['R02']['line'] = 2
        answers['R03']['line'] = 1
        answers['R04']['actual'][1] += 1
        answers['R05']['expected'][0] += 1
        del answers['R06']
        s = score(answers)
        self.assertEqual(s['strict_pass'], 19)
        self.assertEqual(s['detected'], 16)
        self.assertEqual(s['false_alarms'], ['R03'])
        self.assertEqual(s['missed'], ['R01'])
        self.assertFalse(s['complete'])
        self.assertEqual(score({})['strict_pass'], 0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            json.loads('{"x":0,"x":1}', object_pairs_hook=unique)
        with self.assertRaises(ValueError):
            score({'fake': {}})
        for x in (True, float('nan'), float('inf'), '1', None):
            self.assertFalse(valid(dict(KEY['R01'], actual=[x,0])))
        self.assertFalse(valid(dict(KEY['R01'], line=False)))
        self.assertTrue(matches([1.0000005], [1]))
        self.assertFalse(matches([1.000002], [1]))
