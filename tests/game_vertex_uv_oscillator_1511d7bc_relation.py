"""Retained fail-closed GPR relation primitives; calls use the current explicit boundary."""
from tools.tests.game_vertex_uv_oscillator_1511d7bc_static import fields,ALL,SAVED
from tools.tests.game_vertex_uv_oscillator_1511d7bc_symbolic import Rejected
def skeleton(w):
    op,rs,rt,rd,sa,f,imm=fields(w)
    if op==0:mask=(31<<21)if f==8 else(31<<21)|(31<<11)if f==9 else(31<<21)|(31<<16)|(31<<11)
    elif op in(2,3):mask=0
    elif op==15:mask=31<<16
    elif op==17:mask=31<<16 if rs in(0,2,4,6)else 0
    elif op in(1,6,7,22,23,49,53,57,61):mask=31<<21
    else:mask=(31<<21)|(31<<16)
    return w&~mask

def write(E,dr,dc,equal,copy_r=None,copy_c=None):
    out={(a,b)for a,b in E if(dr==0 or a!=dr)and(dc==0 or b!=dc)}
    if dr and copy_r is not None:out|={(dr,b)for a,b in E if a==copy_r and(not dc or b!=dc)}
    if dc and copy_c is not None:out|={(a,dc)for a,b in E if b==copy_c and(not dr or a!=dr)}
    if equal:out.add((dr,dc))
    out.add((0,0));return frozenset(out)

def paired_transfer(n,E,a,b,cfg,uv_reads,check=False):
    issues=[];k,i,*_=n
    def require(ok,why):
        if not ok:issues.append((i,why))
        return ok
    def eq(x,y):return(x,y)in E
    if k=='c':raise Rejected('Call requires the explicit current ABI boundary')
    elif k=='r':
        require(all(eq(r,r)for r in SAVED|{31}),'return preserved GPR/SP/RA differs');out=E
    elif k=='trap':raise Rejected('Unexpected target trap')
    else:
        x,y=a[i],b[i]
        require(skeleton(x)==skeleton(y),'non-GPR instruction bits differ')
        op,rs,rt,rd,sa,f,imm=fields(x);_,cs,ct,cd,_,_,_=fields(y);pair=lambda:eq(rs,cs)and eq(rt,ct)
        out=E
        if op==0:
            if f in(0,2,3):
                ok=require(eq(rt,ct),'shift input differs');out=write(E,rd,cd,ok,rt if sa==0 else None,ct if sa==0 else None)
            elif f in(33,36,37,38,42,43):
                ok=pair()or f in(33,36,37,38)and eq(rs,ct)and eq(rt,cs)
                require(ok,'integer operands have no closed correspondence')
                cr=rt if f in(33,37,38)and rs==0 else rs if f in(33,37,38)and rt==0 else None
                cc=ct if f in(33,37,38)and cs==0 else cs if f in(33,37,38)and ct==0 else None
                out=write(E,rd,cd,ok,cr,cc)
            elif f in(8,9):
                require(eq(rs,cs),'indirect control target differs')
                if f==9:out=write(E,rd,cd,True)
            else:raise Rejected(('Unsupported target SPECIAL',i,hex(x)))
        elif op==3:out=write(E,31,31,True)
        elif op==2:pass
        elif op in(4,5,20,21):require(pair(),'branch operands differ')
        elif op in(1,6,7,22,23):require(eq(rs,cs),'branch sign input differs')
        elif op in(8,9,10,11,12,13,14):
            ok=require(eq(rs,cs),'immediate arithmetic input differs');out=write(E,rt,ct,ok,rs if imm==0 and op in(8,9,13,14)else None,cs if imm==0 and op in(8,9,13,14)else None)
        elif op==15:out=write(E,rt,ct,True,0 if (x&65535)==0 else None,0 if (y&65535)==0 else None)
        elif op in(32,33,35,36,37):out=write(E,rt,ct,require(eq(rs,cs),'load address differs'))
        elif op in(40,41,43):require(eq(rs,cs),'store address differs');require(eq(rt,ct),'store value differs')
        elif op in(49,53,57,61):require(eq(rs,cs),'FP memory address differs');require(rt==ct,'FP memory register differs')
        elif op==17:
            if rs in(4,6):require(eq(rt,ct),'GPR to FP/CSR transfer differs')
            elif rs in(0,2):out=write(E,rt,ct,True)
            else:require(x==y,'FP arithmetic/control instruction differs')
        else:raise Rejected(('Unsupported target opcode',i,hex(x)))
    if check and issues:raise Rejected(issues)
    return out
