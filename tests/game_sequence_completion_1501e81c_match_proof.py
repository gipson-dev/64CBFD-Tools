"""Compare every ordinary sequence-completion path and its binary-only boundary.

The two group slots, camera object, sequence globals and callback arguments are
valid typed objects. Public bytes are stable within each provider epoch; their
reads may commute, while stores and calls remain ordered. Providers may mutate
all public state, overwrite the four-byte private event, all six outgoing homes,
and every volatile register. The initial event byte is observed; its untouched
tail has no portable-C value claim. Camera/event/saved-scene addresses are literal
entry-SP offsets, not rebased roles. The API returns void at all three callers.

A saved scene is defined only on the pre-call scene==0x25 path. A non25->25
transition at the final initializer uses uninitialized private storage in C and
is excluded from ordinary-C qualification. The compiled raw/retail binary flows
are still compared on those paths with arbitrary initial private bytes. This
does not claim portable C private aliases, asynchronous observation, FCSR/traps,
opaque provider implementations, full-parent execution, hardware or gameplay.
"""
from tools.experiments.game_sequence_completion_1501e81c_match import *
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,mask,eq
from collections import Counter
class NeedBranch(Exception):pass
class Completion(Symbolic):
    def __init__(self,words,decisions,group,syms):
        super().__init__(words,());self.decisions=decisions;self.syms=syms;self.group=group;self.visits=set();self.reads=[];self.before_f=self.f[:]
        self.r[4:6]=[('MODE',),group];self.initial=self.r[:];self.binary_only=False;self.private_roles=[]
    def get(self,p,n,record=True):
        value=super().get(p,n,False)
        if record and not(isinstance(p,tuple)and p[0]=='S'):self.reads.append((self.epoch,p,n,value))
        return value
    def put(self,p,v,n,record=True):
        if record and p==self.syms['D_800BE9F0']and 'INITIAL_STACK'in repr(v):self.binary_only=True
        return super().put(p,v,n,record)
    def instruction(self,w):
        op,rs,rt=w>>26,w>>21&31,w>>16&31;imm=((w&65535)^32768)-32768
        if op==37:self.r[rt]=mask(self.get(add(self.r[rs],imm),2),16)
        elif op==12:
            value=self.r[rs];self.r[rt]=value&(w&65535)if isinstance(value,int)else('AND32',value,w&65535)
        elif op==57:self.put(add(self.r[rs],imm),self.f[rt],4)
        else:super().instruction(w)
        self.r[0]=0
    def call(self,target):
        counts={'func_15169040':2,'func_1501D258':2,'func_1501E73C':1,'func_150233E4':0,'func_150235DC':1,'func_1501EA18':1,'func_1501E540':1,'func_1510B32C':4,'func_1501D348':5,'func_1517EE40':6}
        names={self.syms[n]:n for n in counts};name=names[target];count=counts[name]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count));packet=()
        if name=='func_15169040':
            assert args[0]==('S',-8);packet=(self.get(args[0],1,False),);self.private_roles.append(('EVENT',args[0],4))
            for i in range(4):self.put(add(args[0],i),('EVENT_WRITE',self.calls+1,i),1,False)
        self.events.append(('CALL',name,args,packet));self.calls+=1;self.epoch+=1;self.public={}
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls)
        for i in range(6):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def decision(self,pred):
        if isinstance(pred,bool):return pred
        if pred not in self.decisions:raise NeedBranch(pred)
        value=self.decisions[pred];self.path.append((pred,value));return value
    def run(self):
        i=0;steps=0
        while i<len(self.words):
            steps+=1;assert steps<400;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            def delay():self.visits.add(i+1);self.instruction(self.words[i+1])
            if op==3:
                delay();self.r[31]=('LINK',self.calls+1);self.call(((w&0x3FFFFFF)<<2)|0x10000000);i+=2
            elif op==0 and w&63==8:
                target=self.r[rs];delay();assert target==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in (*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
                return tuple(self.path),tuple(self.events),Counter(self.reads),self.binary_only
            elif op in (4,5,20,21):
                a,b=self.r[rs],self.r[rt];pred=(a==b)if isinstance(a,int)and isinstance(b,int)else True if a==b else eq(a,b)
                taken=self.decision(pred)==(op in (4,20));likely=op in (20,21)
                if taken or not likely:delay()
                i=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);i+=1
        raise AssertionError('No return')
def paths(words,group,syms):
    pending=[{}];results={};visits=set();roles=set()
    while pending:
        decisions=pending.pop();m=Completion(words,decisions,group,syms)
        try:row=m.run()
        except NeedBranch as error:
            pred=error.args[0];assert pred not in decisions;pending.extend((decisions|{pred:False},decisions|{pred:True}))
        else:
            key=tuple(sorted(row[0],key=repr));assert key not in results;results[key]=row[1:];visits.update(m.visits);roles.update(m.private_roles)
    return results,visits,roles
def compare(raw,truth,syms=SYMBOLS):
    allrows={};rv=set();tv=set()
    for group in (0,1):
        a,av,ap=paths(raw,group,syms);b,bv,bp=paths(truth,group,syms)
        assert a.keys()==b.keys(),('Path conditions',group,set(a)-set(b),set(b)-set(a))
        for key in a:assert a[key]==b[key],('Dataflow mismatch',group,key,a[key],b[key]);allrows[group,key]=a[key]
        assert ap==bp;rv.update(av);tv.update(bv)
    return allrows,rv,tv
def streams(syms=SYMBOLS):
    return tuple(bound_blob(*payload(O/'candidate-v8-owner.o',FN),syms)),tuple(bound_blob(*payload(O/'original-reference-v9.o',FN),syms))
def main():
    dest=O/'proof-v9.json';assert not dest.exists();source=O/'original-reference-v9.s';source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=O/'original-reference-v9.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);(O/'original-reference-v9.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    raw,truth=streams();assert len(raw)==len(truth)==127 and struct.pack('>127I',*truth)==(O/'original-target.bin').read_bytes()
    rows,rv,tv=compare(raw,truth);binary_only=sum(v[-1]for v in rows.values())
    row=dict(passed=True,function=FN,raw_words=127,retail_words=127,raw_frame=72,retail_frame=72,paths_across_two_groups=len(rows),ordinary_C_paths=len(rows)-binary_only,binary_only_undefined_saved_scene_paths=binary_only,raw_reachable_words=len(rv),retail_reachable_words=len(tv),all_ordered_public_stores_calls_arguments_event_bytes_and_read_multisets_equal=True,all_saved_ABI_state_preserved=True,private_event_incoming_SP_offset=-8,scope=__doc__,source_SHA256=sha(O/'candidate-v8.c'),raw_SHA256=sha(O/'candidate-v8-owner.o'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
