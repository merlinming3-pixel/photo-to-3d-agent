"""python3 tests/test_all.py   不需要 Blender，也不需要下载素材"""
import json,os,subprocess,sys,tempfile,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[os.path.join(R,'scripts'),os.path.join(R,'scripts','motion')]; T=tempfile.mkdtemp(); E=dict(os.environ,P3D_PROJECTS=os.path.join(T,'p')); os.makedirs(E['P3D_PROJECTS'])
def p3(*a,ok=True,views=True):
    if views and a[0]=='score' and 'critic' in a: a=(*a[:2],'--views',img,*a[2:])
    r=subprocess.run([sys.executable,os.path.join(R,'scripts','p3d.py'),*map(str,a)],env=E,capture_output=True,text=True); assert (r.returncode==0)==ok,(a,r.stdout,r.stderr); return r.stdout
def hook(): return subprocess.run([sys.executable,os.path.join(R,'scripts','keep_going.py')],input='{}',env=E,capture_output=True,text=True)
def state(n): return json.load(open(os.path.join(E['P3D_PROJECTS'],n,'state.json'),encoding='utf-8'))
import cv2; img=os.path.join(T,'a.png'); cv2.imwrite(img,np.full((60,80,3),128,np.uint8))
def test_gate():
    p3('new','甲','--tracks','person','--main',img,'--real-person'); assert hook().returncode==0,'还没打过分，不拦'
    p3('score',8,'--by','critic','--file',img,ok=False)                       # 没 begin 不能打分
    p3('begin'); p3('score',9,'--by','self','--file',img,ok=False); p3('score',9,'--by','critic',ok=False)   # 不能自评；要带成果
    assert 'PASS' in p3('score',7,'--by','critic','--file',img); h=hook(); assert h.returncode==2 and 'R1' in h.stderr,'过关后没人回复也要继续'
    assert hook().returncode==2 and hook().returncode==0,'同一处最多拦两次'
    p3('begin'); assert hook().returncode==0,'正在做的时候不拦'; p3('score',7.5,'--by','critic','--file',img)
    p3('begin'); assert 'RETRY' in p3('score',7.5,'--by','critic','--file',img),'P1 决定像不像，过关线是 8'
    p3('begin'); assert 'RETRY' in p3('score',9,'--by','critic','--file',img,'--must','下巴偏宽'),'有必须修的不能过'
    p3('begin'); o=p3('score',7,'--by','critic','--file',img); assert 'BEST' in o and '第 2 次' in o,o; assert state('甲')['issues'][0]['must']==['下巴偏宽']
def test_feedback():
    p3('feedback','手背朝外','--step','P1'); s=state('甲'); assert s['steps'][s['at']]['id']=='P1' and s['steps'][3]['status']=='todo'
    p3('begin'); assert 'RETRY' in p3('score',9,'--by','critic','--file',img),'人的意见没逐条确认不能过'
    p3('resolve',1,'--evidence','好',ok=False); p3('resolve',1,'--evidence','第 95–155 帧拇指在头侧，手心夹角 0.9'); p3('begin'); assert 'PASS' in p3('score',8,'--by','critic','--file',img); assert '手背朝外' in p3('brief')
    p3('begin'); assert 'PASS' in p3('score',8,'--by','human'),'人可以直接打分放行'; assert len(os.listdir(os.path.join(E['P3D_PROJECTS'],'甲','archive')))==3
def test_tracks():
    p3('new','乙','--tracks','person,unseen,motion'); i=[x['id'] for x in state('乙')['steps']]; assert i[0]=='R0' and i[-1]=='Z' and i.count('Z')==1 and 'M2' in i; p3('new','../x',ok=False); p3('new','丙','--tracks','xx',ok=False)
def test_sun():
    from sun import sun,direction; import datetime as D
    e,a=sun(0,0,D.date(2026,3,20),12.12,0); assert e>88; e,a=sun(40,0,D.date(2026,6,21),12.03,0); assert abs(e-73.4)<.6 and abs(a-180)<3; v=direction(10,90); assert v[0]>.9 and abs(v[1])<1e-6
def walk(n=80):
    t=np.arange(n)/24*2*np.pi*.9; P={k:np.zeros((n,3)) for k in ('pelvis','neck_01','head')}; P['neck_01'][:,1]=.5; P['head'][:,1]=.65
    for s,g in (('l',1),('r',-1)):
        a=np.radians(4+12*np.sin(t)*g); e=np.radians(18+14*np.sin(t)*g); sh=np.array([.18*g,.45,0]); d=lambda q:np.stack([0*q,-np.cos(q),np.sin(q)],1); P['upperarm_'+s]=np.tile(sh,(n,1)); P['lowerarm_'+s]=sh+.3*d(a); P['hand_'+s]=P['lowerarm_'+s]+.26*d(a+e); f=d(a+e); P['middle_01_'+s]=P['hand_'+s]+.09*f; w=np.cross(np.tile([1.,0,0],(n,1)),f)*-1; w*=np.sign(w[:,2:]); P['index_01_'+s]=P['middle_01_'+s]+.02*w; P['pinky_01_'+s]=P['middle_01_'+s]-.04*w
        for k,l in (('calf_',.42),('foot_',.8)): q=np.radians(18*np.sin(t+np.pi*(g<0))); P[k+s]=np.stack([0*t+.09*g,-l*np.cos(q),l*np.sin(q)],1)
    return P
def test_anatomy():
    from anatomy import angles,palm,palm_to,pops; P=walk(); o=angles(P); assert abs(np.ptp(o['肩前后摆l'])-24)<1.5 and abs(np.ptp(o['肘屈r'])-28)<2; assert not pops(P)
    n=-palm(P,'r')[2]; assert (n[:,0]>.8).all(),'垂手时右手手心朝身体内侧'; n=-palm(P,'l')[2]; assert (n[:,0]<-.8).all()
    P['calf_l'][40,2]+=.12; b=pops(P); assert len(b)==1 and '40' in b[0],b
    Q=dict(hand_r=np.array([[-.4,.6,.2]]),middle_01_r=np.array([[-.4,.7,.2]]),index_01_r=np.array([[-.38,.69,.2]]),pinky_01_r=np.array([[-.44,.69,.2]])); assert palm_to(Q,'r',[-.4,.6,4],[0])[0]>.95,'举右手、拇指在头侧 = 手心朝前'
    Q['index_01_r'],Q['pinky_01_r']=Q['pinky_01_r'],Q['index_01_r']; assert palm_to(Q,'r',[-.4,.6,4],[0])[0]<-.95
def to_s1(n):
    p3('new',n,'--tracks','scene','--main',img)
    for _ in range(2): p3('begin'); p3('score',9,'--by','human')
    p3('begin')
def test_feedback_kept():
    """写错步骤要报错且不留下半条；退回重做后，不能再选回人否定过的旧版"""
    to_s1('返工'); p3('score',9,'--by','critic','--file',img); r=subprocess.run([sys.executable,os.path.join(R,'scripts','p3d.py'),'feedback','窗户歪','--step','S9'],env=E,capture_output=True,text=True)
    assert r.returncode and '记下意见' not in r.stdout and not state('返工')['feedback'],r.stdout
    p3('feedback','比例不对','--step','S1')
    for v in (5,6,5.5): p3('begin'); o=p3('score',v,'--by','critic','--file',img)
    assert 'BEST' in o and '第 3 次' in o and '6 分' in o,o
def test_views_draft():
    to_s1('草稿'); p3('score',9,'--by','critic','--file',img,ok=False,views=False)
    assert 'DRAFT' in p3('score',8,'--draft','--by','critic','--file',img); s=state('草稿'); x=s['steps'][s['at']]; assert x['id']=='S1' and x['status']=='doing' and x['attempts'][-1]['score'] is None,'草稿够分不算过关'
    assert 'PASS' in p3('score',8,'--by','critic','--file',img); p3('begin'); assert 'RETRY' in p3('score',5,'--draft','--by','critic','--file',img)
def test_parts():
    to_s1('分工'); N=[f'块{i}' for i in range(8)]; p3('split',*N); p3('score',9,'--by','critic','--file',img,ok=False); p3('part','没有','start',ok=False); p3('part','块0','done','--file',img,ok=False)
    run=lambda *a:[q.wait() for q in [subprocess.Popen([sys.executable,os.path.join(R,'scripts','p3d.py'),'part',n,*a],env=E,stdout=subprocess.DEVNULL) for n in N]]
    assert not any(run('start')) and not any(run('done','--file',img)); P=state('分工')['steps'][2]['parts']; assert all(w['status']=='done' for w in P.values()),'同时写状态不能互相盖掉'
    p3('brief'); assert 'RETRY' in p3('score',5,'--by','critic','--file',img); p3('begin'); assert '沿用' in p3('split','块1'); p3('score',9,'--by','critic','--file',img,ok=False); p3('part','块1','start'); p3('part','块1','done','--file',img)
    assert 'PASS' in p3('score',8,'--by','critic','--file',img); o=p3('time'); assert '分工' in o and '合计' in o,o
    p3('feedback','地面高了','--step','S1'); assert 'parts' in state('分工')['steps'][2]
def test_until():
    p3('new','停','--tracks','scene','--until','S1'); o=p3('status'); assert 'S1' in o and 'S2' not in o
    for _ in range(3): p3('begin'); o=p3('score',9,'--by','human')
    assert '等人说继续' in o; assert hook().returncode==0; o=p3('extend'); assert 'S2' in o and 'Z' in o; p3('new','错','--until','X9',ok=False)
def test_unknown():
    sys.path.insert(0,os.path.join(R,'scripts')); import numpy as np,cv2; from match_camera import solve_unknown
    w,h=1600,900; f=1400.; r,t=cv2.Rodrigues(cv2.Rodrigues(np.array([0,.45,0.]))[0]@np.array([[1,0,0],[0,0,-1],[0,1,0.]]))[0],np.array([0.,2,18]); K=np.array([[f,0,w/2],[0,f,h/2],[0,0,1]])
    X=[[x,y,z] for x in (-6,6) for y in (0,6) for z in (0,5)]+[[-6.7,0,5.2],[6.7,0,5.2],[-6.7,-1.3,0],[6.7,-1.3,0]]; E=X[:8]+[['-6-檐',0,5.2],['6+檐',0,5.2],['-6-檐','-台',0],['6+檐','-台',0]]
    px=cv2.projectPoints(np.array(X,float),r,t,K,None)[0][:,0]+np.random.default_rng(1).normal(0,.3,(12,2)); b,u=solve_unknown([dict(name=str(i),xyz=e,px=q.tolist()) for i,(e,q) in enumerate(zip(E,px))],{'檐':.3,'台':.8},w,h)
    assert abs(u['檐'][0]-.7)<.03 and abs(u['台'][0]-1.3)<.06 and b[0]<1,(u,b[0])
def test_compare():
    m=np.zeros((400,300),np.uint8); cv2.circle(m,(150,200),80,255,-1); k=np.zeros_like(m); cv2.circle(k,(156,200),80,255,-1); f=[os.path.join(T,x) for x in ('m.png','k.png','o.png')]; cv2.imwrite(f[0],m); cv2.imwrite(f[1],k); r=subprocess.run([sys.executable,os.path.join(R,'scripts','compare.py'),f[0],f[1],'--out',f[2],'--mask-a',f[0],'--mask-b',f[1]],capture_output=True,text=True).stdout; assert '最大 6.0' in r,r
def test_camera():
    from match_camera import solve; r=np.random.default_rng(1); P=np.c_[r.uniform(-4,4,10),r.uniform(-3,6,10),r.uniform(0,5,10)]; loc=np.array([2,-15,1.6]); z=np.array([0,0,2.5])-loc; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); q=(P-loc)@np.stack([x,np.cross(z,x),z]).T; U=q[:,:2]/q[:,2:]*2900+[2000,1500]; e,f,M,t,_=solve(P,U,4000,3000); assert e<.5 and abs(f-2900)<30 and np.linalg.norm(-M.T@t-loc)<.15
def test_sheet():
    d=os.path.join(T,'f'); os.makedirs(d)
    for i in range(1,21): a=np.zeros((90,160,3),np.uint8); cv2.circle(a,(20+i*5,45 if i!=11 else 15),12,(255,255,255),-1); cv2.imwrite(os.path.join(d,f'{i:04d}.png'),a)
    r=subprocess.run([sys.executable,os.path.join(R,'scripts','sheet.py'),d,'--out',os.path.join(T,'s.png')],capture_output=True,text=True).stdout; assert '11' in r.split('突变帧')[1] or '12' in r.split('突变帧')[1],r
if __name__=='__main__':
    n=0
    for k,v in list(globals().items()):
        if k.startswith('test_'): v(); n+=1; print('✓',k)
    print(f'全部 {n} 项通过')
