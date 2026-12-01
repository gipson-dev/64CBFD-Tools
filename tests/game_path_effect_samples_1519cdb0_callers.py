"""Original complete wrappers and 61-word effect helper with bounded nested APIs."""
from dataclasses import replace
import hashlib,itertools,json,struct
from tools.experiments import game_path_effect_samples_1519cdb0_compile as r
from tools.experiments import game_path_effect_samples_1519cdb0_packet as target_packet
from tools.tests import game_path_effect_samples_1519cdb0_guest as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_effect_position_payload import complete
RESET,INITIALIZE,CURRENT,SLOT=0x1505F188,0x1505C7D8,0x800C3E78,0x800D121C
WRAPPERS=((0x1519C948,.25,28),(0x1519C970,.5,29),(0x1519C998,.2,29))
class Oracle(g.Oracle):
    def __init__(self,words,m,c,entry,connected):
        self.ordinal=0;self.nested=[];self.pending=None
        args=(g.ACTOR,) if entry!=g.ENTRY else (g.ACTOR,c.scale,c.effect)
        FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=args)
        self.hi,self.lo,self.condition=0x89ABCDEF,0x76543210,False
    def record_call(self,t):
        if t==g.ENTRY:
            a=tuple(map(g.u32,self.arguments(3)))
            assert a==(g.ACTOR,self.case.scale,self.case.effect)
        elif t==g.CALL:
            a=(self.f[12],self.f[14],self.r[6],self.r[7],
               *(self.get(self.r[29]+16+4*i,4) for i in range(4)))
            self.pending=tuple(map(g.u32,a))
        else:
            assert t in (RESET,INITIALIZE),hex(t)
            a=tuple(map(g.u32,self.arguments(1 if t==RESET else 2)))
            self.nested.append((t,a))
        self.calls.append((t,tuple(map(g.u32,a))));self.events.append(('CALL',t,a))
    def hook(self,t):
        assert t in (RESET,INITIALIZE),hex(t)
        if t==RESET:
            assert self.nested[-1]==(RESET,(SLOT,))
            for i in range(812):self.memory[SLOT+i]=0
            g.effects(self.memory,self.case,self.ordinal);self.ordinal+=1
        else:
            assert self.nested[-1]==(INITIALIZE,(SLOT,25))
            x,y,z,effect,ownerIndex,ownerId,a6,a7=self.pending
            for p,n,v in ((0x800D1230,4,x),(0x800D1234,4,y),(0x800D1238,4,z),
                          (0x800D1340,1,ownerIndex+1),(0x800D1292,2,ownerId),
                          (0x800D1359,1,a6),(0x800D1510,4,a7),
                          (0x800D12EC,1,effect+1),(0x800D1330,4,g.bits(100.)),
                          (0x800D1368,4,g.bits(.5)),(0x800D136C,4,g.bits(.5)),(CURRENT,1,25)):
                assert g.get(self.memory,p,n)==v&((1<<(n*8))-1),(hex(p),n,v)
            # A bounded initializer may update the published slot and current ID.
            g.put(self.memory,SLOT+0x10,0x87654321)
            g.put(self.memory,CURRENT,7,1)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
        self.f[:20]=[0xA5000000+i for i in range(20)]
        self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=0xDEADBEEF
def main():
    target_packet.prepare()
    elf=(r.B/'conker/build/conker.us.elf').read_bytes()
    from tools.experiments.game_actor_classifier_candidates import sections
    section=sections(r.B/'conker/build/conker.us.elf')['.game'];base,game=section
    helper=(r.O/'original-func_1505D1C4.bin').read_bytes()
    assert len(helper)==244 and game[g.CALL-base:g.CALL-base+244]==helper
    helpers=dict(zip(range(g.CALL,g.CALL+244,4),struct.unpack('>61I',helper)))
    truth=struct.unpack('>112I',(r.O/'original-func_1519CDB0.bin').read_bytes())
    canonical_data,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if target_packet.installed()else r.O/'selected-generated-owner.o'),r.FN)
    symbols={n:row[1] for _,n,row,_ in r.symbol_rows(elf) if n}
    canonical=tuple(r.bound_blob(canonical_data,refs,symbols));assert canonical==truth[:110]
    images=(truth,g.load('selected'),canonical)
    executions=cases=0;nested_calls=0
    for entry,scale,effect in WRAPPERS+((g.ENTRY,.25,28),):
        if entry!=g.ENTRY:
            blob=(r.O/('original-func_'+format(entry,'X')+'.bin')).read_bytes()
            assert game[entry-base:entry-base+len(blob)]==blob
            wrapper=struct.unpack('>'+str(len(blob)//4)+'I',blob)
        for count,head,stop,mutation,phase,seed in itertools.product((0,2),(0,3),(0,1),range(4),(0,8),(0,25)):
            c=g.Case(count=count,head=head,stop=stop,scale=g.bits(scale),effect=effect,mutation=mutation,phase=phase,seed=seed)
            initial=g.fixture(c)
            for i in range(812):initial.setdefault(SLOT+i,(i*17+seed)&255)
            g.put(initial,CURRENT,0xE1,1);models=[]
            for body in images:
                connected=dict(helpers)
                if entry!=g.ENTRY:connected.update(zip(range(g.ENTRY,g.ENTRY+len(body)*4,4),body))
                model=Oracle(wrapper if entry!=g.ENTRY else body,initial,c,entry,connected).run()
                assert g.get(model.memory,CURRENT,1)==0xE1
                assert model.r[29]==g.STACK+phase
                assert all(model.r[i]==model.before[i] for i in (*range(16,24),28,30,31))
                models.append(model);executions+=1
            for model in models[1:]:
                assert g.public(model.memory)==g.public(models[0].memory)
                assert model.calls==models[0].calls and model.nested==models[0].nested
                assert complete(model)==complete(models[0])
            nested_calls+=len(models[0].nested);cases+=1
    q=dict(function=r.FN,complete_original_callers=3,byte_exact_existing_effect_helper_words=61,
        bounded_nested_providers=['func_1505F188','func_1505C7D8'],all8_effect_arguments_observed=True,
        actual_helper_initialization_fields_independently_checked=True,current_object_id_restored=True,
        cases=cases,executions=executions,original_nested_calls=nested_calls,
        raw_and_guarded_complete_final_machine_states_equal_original=True,
        source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-caller-callee-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
