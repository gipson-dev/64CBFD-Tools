"""Fresh exact native wires from the full original direct/caller guest executions."""
from tools.tests.game_double_bank_quad_renderer_1510e120_match_callers import *
from tools.tests.game_double_bank_quad_renderer_1510e120_match_sdk import preamble,descriptor,definition
import re
KINDS={SYMBOLS['func_150A7D00']:1,SYMBOLS['func_1510D0EC']:2,SYMBOLS['func_1506196C']:3,ENTRY:4,RANGE:5,AFTER:6}

def prefix():
    source=(B/'conker/src/game_1944C0.c').read_text();node=source[source.index('typedef struct ListNode {'):source.index('} ListNode;')+len('} ListNode;')]
    a=source.index('extern Mtx D_80089470;');b=source.index('/* Render selected descriptor lists',a)
    extra='extern struct115 D_8008B4A8[];\nextern u8 D_800DCE50[0x340];\nextern s8 D_800DD190;\nextern void *D_800DD198[];\nextern s32 D_8003C8E0;\nextern u8 D_800D2DAB;\nextern u32 D_800DD218,D_800DD21C;\n'
    return preamble((O/'candidate-v13.c').read_text())+'\n#include "structs.h"\n'+node+'\n'+descriptor()+'\n'+source[a:b]+'\n'+extra

def word_map():
    result={}
    def add_at(at,n,kind=0):
        v=(n,kind)
        if at in result:assert result[at]==v,(hex(at),result[at],v)
        result[at]=v
    for at in range(OUTPUT,OUTPUT+2048,4):add_at(at,4)
    for at in range(TABLE,TABLE+1024,4):add_at(at,4)
    for record in(RECORD,SECOND):
        add_at(record+8,4,2);add_at(record+0x110,4,3)
        for off in(0x114,0x118,0x11C):add_at(record+off,4,1)
    for at in range(HEADS,HEADS+832,4):add_at(at,4,2)
    for at in range(ITER,ITER+24,4):add_at(at,4,3)
    for at in range(SYMBOLS['D_800BE9C8'],SYMBOLS['D_800BE9C8']+8,4):add_at(at,4,4)
    for i in range(101):
        for off in(8,16,20,32,36):add_at(DESC+i*52+off,4)
    for typ,decl in re.findall(r'extern\s+(s16|u16|s32|u32)\s+([^;]+);',prefix()):
        n=2 if '16'in typ else 4
        for name in re.findall(r'\bD_[0-9A-F]{8}\b',decl):add_at(SYMBOLS[name],n)
    rows=sorted((p,n,k)for p,(n,k)in result.items())
    for a,b in zip(rows,rows[1:]):assert a[0]+a[1]<=b[0],(a,b)
    return rows

def event(m,t,args):return dict(kind=KINDS[t],args=tuple(args),before=m.snapshot(),after=None,result=0)
class Direct(Machine):
    def __init__(self,c):
        super().__init__(original_words(),c);self.ev=[event(self,ENTRY,(OUTPUT,RECORD,U(H(c.view))))];self.pending=None
    def record_call(self,t):
        super().record_call(t);self.ev.append(event(self,t,self.calls[-1][1]));self.pending=len(self.ev)-1
    def hook(self,t):
        super().hook(t);self.ev[self.pending].update(after=self.snapshot(),result=U(self.r[2]));self.pending=None
    def run(self):
        super().run();self.ev[0].update(after=self.snapshot(),result=U(self.r[2]));return self

class EventCode(ParentCode):
    def __getitem__(self,pc):
        m=self.owner
        if m.open and pc==m.open[-1][0]:
            _,i=m.open.pop();m.ev[i].update(after=m.snapshot(),result=U(m.r[2]))
        return super().__getitem__(pc)
class Parent(ParentMachine):
    def __init__(self,c):
        super().__init__(c,original_words());self.ev=[];self.open=[];self.pending=None;self.code=EventCode(self.code,self)
    def record_call(self,t):
        super().record_call(t)
        if t==ENTRY:args=self.called_roots[-1]
        elif t==RANGE:args=(U(self.case.selector),0x11111111,0x22222222)
        elif t==AFTER:args=self.parent_events[-1][1]
        else:args=self.calls[-1][1]
        self.ev.append(event(self,t,args));i=len(self.ev)-1
        if t in(ENTRY,RANGE,AFTER):self.open.append((self.r[31],i))
        else:self.pending=i
    def hook(self,t):
        super().hook(t);self.ev[self.pending].update(after=self.snapshot(),result=U(self.r[2]));self.pending=None

def delta(base,value):
    assert len(base)==len(value);out=bytearray();i=0
    while i<len(value):
        if value[i]==base[i]:i+=1;continue
        start=i;piece=[]
        while i<len(value)and value[i]!=base[i]and len(piece)<255:piece.append(value[i]);i+=1
        out+=struct.pack('>HB',start,len(piece))+bytes(piece)
    return bytes(out)+b'\xff\xff'

def main():
    dest=O/'vectors-v32.json';inc=O/'native-v32-vectors.inc';assert not dest.exists()and not inc.exists()
    for n in('guest-v26','callers-v30','literal-v28','inventory-v25','owner-sdk-v24','mmap-probe-v31'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    base=[wire(fixture(Case(seed=s)))for s in range(4)]+[parent_wire(parent_fixture(ParentCase(seed=s)))for s in range(4)]
    packed=[];ids={};evrows=[];rows=[];counts=[0,0]
    def pack(value,b):
        key=(b,delta(base[b],value))
        if key not in ids:ids[key]=len(packed);packed.append(key)
        return ids[key]
    parents=list(parent_cases());chosen=list(dict.fromkeys(parents[::5]+[c for c in parents if c.selector!=1]))
    allcases=[(0,c)for c in cases()if native_valid(c)]+[(1,c)for c in chosen]
    for kind,c in allcases:
        m=Direct(c)if kind==0 else Parent(c);initial=m.snapshot();m.run();assert preserved(m)
        assert all(e['after']is not None for e in m.ev)and not getattr(m,'open',[])
        first=len(evrows);baseid=kind*4+c.seed
        for e in m.ev:
            args=list(e['args'])+[0]*(4-len(e['args']))
            evrows.append('{%d,%d,{%s},%d,%d,0x%08Xu}'%(e['kind'],len(e['args']),','.join('0x%08Xu'%v for v in args),pack(e['before'],baseid),pack(e['after'],baseid),e['result']))
        rows.append('{%d,%d,0x%08Xu,0x%08Xu,%d,%d,%d,%d,0x%08Xu,%d,%d}'%(kind,getattr(c,'row',0),U(getattr(c,'selector',1)),U(c.view),c.pattern,c.mutation,pack(initial,baseid),pack(m.snapshot(),baseid),U(m.r[2]),first,len(m.ev)));counts[kind]+=1
    def array(data):return '{'+','.join(map(str,data))+'}'
    text='static const u8 base_wires[8][MAXWIRE]={'+',\n'.join(array(b)for b in base)+'};\n'
    text+='\n'.join('static const u8 delta_%d[]=%s;'%(i,array(d))for i,(_,d)in enumerate(packed))+'\n'
    text+='static const struct Packed packed[]={'+','.join('{%d,delta_%d}'%(b,i)for i,(b,_)in enumerate(packed))+'};\n'
    text+='static const struct Event events[]={\n'+',\n'.join(evrows)+'\n};\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n'
    inc.write_bytes(text.encode());(O/'native-prefix-v32.h').write_bytes(prefix().encode())
    schema=dict(word_map=word_map(),regions=[REGIONS,PARENT_REGIONS],pages=sorted({a&~4095 for p,n in PARENT_REGIONS for a in range(p&~4095,((p+n+4095)&~4095),4096)}))
    (O/'native-schema-v32.json').write_text(json.dumps(schema,indent=2)+'\n')
    row=dict(passed=True,cases=len(rows),direct_cases=counts[0],complete_parent_cases=counts[1],complete_parent_range_and_after_C_required=True,public_wire_bytes=[len(base[0]),len(base[4])],events=len(evrows),exact_delta_blobs=len(packed),base_wires=8,vector_SHA256=sha(inc),prefix_SHA256=hashlib.sha256(prefix().encode()).hexdigest(),source_SHA256=sha(O/'candidate-v13.c'),every_original_guest_event_wire_compared_without_hashes_or_byte_masks=True,native_valid_domain_only=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
