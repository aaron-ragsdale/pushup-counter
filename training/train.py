"""python train.py windows.json model.json. Requires numpy and scikit-learn."""
import sys,json
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix
data=json.load(open(sys.argv[1]))
rows=data['windows']
labels=['Full','Shallow','Knee-supported']
# Reconstructed trial labels. Clip 10 is tentative. See training notes.
groups=np.array([int(r['name'][-2:]) for r in rows])
assert set(groups)==set(range(1,11))
y=np.where(groups<=3,0,np.where(groups<=6,1,2))
X=np.array([r['x'] for r in rows])
S=np.array([r['stats'] for r in rows])
def forward(x,p):
    cache=[]
    for i,d in enumerate((1,2,4)):
        a=np.concatenate([x,np.pad(x[:,:-d],((0,0),(d,0),(0,0)))],axis=2)
        x=np.tanh(a@p[2*i]+p[2*i+1])
        cache.append((a,x,d))
    mean=x.mean(1)
    z=mean@p[-2]+p[-1]
    e=np.exp(z-z.max(1,keepdims=True))
    return e/e.sum(1,keepdims=True),cache,mean
def train_tcn(x,t):
    rng=np.random.default_rng(23)
    p=[]
    for n,k in [(10,8),(16,8),(16,8),(8,3)]:
        p.extend([rng.normal(0,1/np.sqrt(n),(n,k)),np.zeros(k)])
    m=[np.zeros_like(w) for w in p]
    v=[np.zeros_like(w) for w in p]
    for epoch in range(1,101):
        prob,cache,mean=forward(x,p)
        g=(prob-np.eye(3)[t])/len(t)
        grad=[mean.T@g,g.sum(0)]
        g=(g@p[-2].T)[:,None,:]/x.shape[1]
        for i in reversed(range(3)):
            a,out,d=cache[i]
            g=g*(1-out**2)
            grad=[a.reshape(-1,a.shape[2]).T@g.reshape(-1,8),g.sum((0,1))]+grad
            g,lag=np.split(g@p[2*i].T,2,axis=2)
            g[:,:-d]+=lag[:,d:]
        for i,u in enumerate(grad):
            m[i]=.9*m[i]+.1*u
            v[i]=.999*v[i]+.001*u*u
            p[i]-=.01*(m[i]/(1-.9**epoch))/(np.sqrt(v[i]/(1-.999**epoch))+1e-8)
    return p
def fit(sel):
    rf=RandomForestClassifier(n_estimators=24,max_depth=4,min_samples_leaf=3,random_state=23)
    rf.fit(S[sel],y[sel])
    return rf,train_tcn(X[sel],y[sel])
pred=np.zeros((2,len(y)),int)
for held in np.unique(groups):
    test=groups==held
    rf,p=fit(~test)
    pred[0,test]=rf.predict(S[test])
    pred[1,test]=forward(X[test],p)[0].argmax(1)
for name,r in zip(['Forest','TCN'],pred):
    print(name,(r==y).sum(),len(y),confusion_matrix(y,r),sep='\n')
rf,p=fit(groups>0)
def export_tree(t):
    nodes=[]
    for i,(l,r) in enumerate(zip(t.children_left,t.children_right)):
        if l<0:
            probs=t.value[i,0]
            nodes.append([(probs/probs.sum()).round(7).tolist()])
        else:nodes.append([int(t.feature[i]),float(t.threshold[i]),int(l),int(r)])
    return nodes
def params(i):
    return dict(weights=p[2*i].T.round(7).tolist(),bias=p[2*i+1].round(7).tolist())
model=dict(**data['spec'],labels=labels,version='pushup-diagonal-v1',
           forest=[export_tree(e.tree_) for e in rf.estimators_],
           layers=[dict(**params(i),dilation=d) for i,d in enumerate((1,2,4))],head=params(3))
json.dump(model,open(sys.argv[2],'w'),separators=(',',':'))
if len(sys.argv)>3:
    json.dump([rf.predict_proba(S).tolist(),forward(X,p)[0].tolist()],open(sys.argv[3],'w'))
