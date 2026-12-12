from math import isclose, sqrt
from .benchmark import run, train
from .fields import field, suite, history, catalog
from .memory import Space, encode


def test_matched_lower_orders():
    q = suite()
    for order in (1,2):
        assert encode(q['joint'],order) == encode(q['split'],order)
    assert encode(q['joint']) != encode(q['split'])
    assert len(list(catalog())) == 330


def test_relabeling():
    for order in (None,1,2,3):
        for seed in range(10):
            assert encode(field((3,4),salt=seed),order) == encode(field((5,2),salt=999),order)


def test_no_exposure():
    for m in list_first_three():
        assert not m.read(suite()['joint'])
        assert not m.read(suite()['split'])
        assert not m.read(suite()['bare_ring'])


def list_first_three():
    stream = train('inscribed','exact',None)
    for _ in range(3):
        yield next(stream)


def test_explicit_dense_vector():
    m = Space('vector',512,7)
    def dense(row):
        atoms = [(m.vsa.bind(m.vsa.atom('kind/'+str(k)),m.vsa.atom('slot/'+s)),n)
                 for (k,s),n in row.items()]
        x = [sum(n*(1-2*((a>>i)&1)) for a,n in atoms) for i in range(512)]
        return [v/sqrt(sum(t*t for t in x)) for v in x]
    g = [0]*512
    for f in history()[:3]:
        m.learn(f)
        g = [a+b for a,b in zip(g,dense(encode(f)))]
    for f in suite().values():
        expected = sum(a*b for a,b in zip(g,dense(encode(f))))/sqrt(sum(a*a for a in g))
        assert isclose(expected,m.read(f),abs_tol=1e-10)


def test_interventions():
    for method in ('vector','symbolic'):
        for mode in ('pairs','contacts'):
            assert all(abs(t['gap'])<1e-10 for t in run('inscribed',method,mode))
        t = run('inscribed',method,'whole')
        assert t[2] == t[3]
        assert t[2]['gap'] > t[1]['gap']
        assert t[2]['partial'] < t[1]['partial']
        p = run('inscribed',method,'parts')
        assert p[2]['partial'] > p[1]['partial']
        f = run('frozen',method,'whole')
        assert all(r == f[1] for r in f[2:])
        assert run('split',method,'whole')[2]['gap'] < 0
        assert run('matched',method,'whole')[2]['gap'] > 0
