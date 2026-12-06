"""Small fail-closed R4300 GPR/CFG analysis with explicit delay states."""
from collections import deque
ALL=frozenset(range(32));SAVED=frozenset({0,*range(16,24),28,29,30})
def fields(w):return w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63,((w&65535)^32768)-32768
def rw(w):
    op,rs,rt,rd,sa,f,imm=fields(w);r=set();d=set()
    if op==0:
        if f in(0,2,3):r={rt};d={rd}
        elif f in(4,6,7,32,33,34,35,36,37,38,39,42,43):r={rs,rt};d={rd}
        elif f==8:r={rs}
        elif f==9:r={rs};d={rd}
        elif f in(16,18):d={rd}
        elif f in(17,19):r={rs}
        elif f in(24,25,26,27):r={rs,rt}
        elif f==13:pass
        else:raise AssertionError(('Unknown SPECIAL',hex(w)))
    elif op in(2,3):
        if op==3:d={31}
    elif op==1:
        assert rt in(0,1,2,3),('Unsupported link REGIMM',hex(w));r={rs}
    elif op in(4,5,20,21):r={rs,rt}
    elif op in(6,7,22,23):r={rs}
    elif op in(8,9,10,11,12,13,14):r={rs};d={rt}
    elif op==15:d={rt}
    elif op==17:
        if rs in(0,2):d={rt}
        elif rs in(4,6):r={rt}
        else:assert rs in(8,16,17,20,21),('Unknown COP1',hex(w))
    elif op in(32,33,34,35,36,37,38):r={rs};d={rt}
    elif op in(40,41,42,43,46,63):r={rs,rt}
    elif op in(49,53,57,61):r={rs}
    else:raise AssertionError(('Unknown opcode',hex(w)))
    return frozenset(r-{0}),frozenset(d-{0})
class CFG:
    def __init__(self,words,entry):
        self.words=tuple(words);self.entry=entry;self.start=('i',0);self.edges={};self.calls={};self.returns=[]
        todo=deque([self.start])
        while todo:
            n=todo.popleft()
            if n in self.edges:continue
            kind,i,*rest=n
            if kind=='d':out=[rest[0]]
            elif kind in('r','trap'):out=[]
            elif kind=='c':out=[('r',i)]if self.calls[i]['tail']else[('i',i+2)]
            else:
                assert 0<=i<len(self.words),('Outside body',n)
                w=self.words[i];op,rs,rt,rd,sa,f,imm=fields(w);rw(w)
                delay=lambda target:('d',i+1,target)
                if op in(2,3):
                    target=((entry+i*4+4)&0xF0000000)|((w&0x3FFFFFF)<<2)
                    if op==3 or not entry<=target<entry+len(self.words)*4:
                        self.calls[i]=dict(target=target,tail=op==2);out=[delay(('c',i))]
                    else:out=[delay(('i',(target-entry)//4))]
                elif op==0 and f in(8,9):
                    if f==8:assert rs==31;out=[delay(('r',i))]
                    else:self.calls[i]=dict(target=None,tail=False);out=[delay(('c',i))]
                elif op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8:
                    target=i+1+imm;assert 0<=target<len(self.words)
                    likely=op in(20,21,22,23)or op==1 and rt in(2,3)or op==17 and rs==8 and rt&2
                    yes,no=True,True
                    if op in(4,20)and rs==rt:no=False
                    if op in(5,21)and rs==rt:yes=False
                    if op in(6,22)and rs==0:no=False
                    if op in(7,23)and rs==0:yes=False
                    out=([delay(('i',target))]if yes else[])+([('i',i+2)if likely else delay(('i',i+2))]if no else[])
                elif op==0 and f==13:out=[('trap',i)]
                else:out=[('i',i+1)]
            if kind=='r':self.returns.append(n)
            self.edges[n]=tuple(dict.fromkeys(out));todo.extend(out)
        self.predecessors={n:[]for n in self.edges}
        for n,outs in self.edges.items():
            for t in outs:self.predecessors[t].append(n)
    def node_rw(self,n,summaries):
        k,i,*_=n
        if k in('i','d'):return rw(self.words[i])
        if k=='c':
            key=self.calls[i]['target'];s=summaries[key];return frozenset(s['reads']),frozenset(s['writes'])
        return frozenset(),frozenset()
    def incoming_summary(self,summaries):
        incoming={n:ALL for n in self.edges};outgoing=dict(incoming);incoming[self.start]=frozenset({0});changed=True;passes=0
        while changed:
            changed=False;passes+=1;assert passes<1000
            for n in self.edges:
                new=frozenset.intersection(*(outgoing[x]for x in self.predecessors[n]))if self.predecessors[n]else ALL
                if n==self.start:new=new&{0}
                out=new|self.node_rw(n,summaries)[1]
                if new!=incoming[n]or out!=outgoing[n]:changed=True;incoming[n]=new;outgoing[n]=out
        reads=set()
        for n in self.edges:reads|=self.node_rw(n,summaries)[0]-incoming[n]
        writes=frozenset.intersection(*(outgoing[n]for n in self.returns))if self.returns else frozenset()
        return dict(reads=sorted(reads-{0}),writes=sorted(writes-{0}),states=len(self.edges),reachable_words=sorted({n[1]for n in self.edges if n[0]in('i','d')}),fixed_point_passes=passes)
    def liveness(self,summaries):
        live={n:frozenset()for n in self.edges};changed=True;passes=0
        while changed:
            changed=False;passes+=1;assert passes<1000
            for n in reversed(self.edges):
                use,defs=self.node_rw(n,summaries);after=frozenset.union(*(live[t]for t in self.edges[n]))if self.edges[n]else frozenset();new=use|(after-defs)
                if new!=live[n]:live[n]=new;changed=True
        return live,passes
