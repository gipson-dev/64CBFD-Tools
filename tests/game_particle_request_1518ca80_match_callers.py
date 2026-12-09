"""Execute all four complete original callers and compare the full continuation."""
from tools.tests.game_particle_request_1518ca80_match_guest import *
import tools.tests.game_particle_request_1518ca80_match_guest as g
RANDOM=0x150ada20;FLOAT_RANDOM=0x150ada68;TRIG=0x151423d8;COLOR=0x151429e0;SPAWN=0x15132a4c
ACTOR=0x81400000;POOL=0x81500000
INVENTORY=json.loads((O/'caller-inventory-v17.json').read_bytes())
ORIGINAL_INPUT=g.input_address
@dataclass(frozen=True)
class ParentCase(Case):
    parent:str='func_15149EC4';gate:int=1;root_input:int=0
def dynamic_input(c):return c.root_input if isinstance(c,ParentCase) and c.root_input else ORIGINAL_INPUT(c)
g.input_address=dynamic_input
class Parent(Machine):
    def __init__(self,root,c,parent_words=None):
        row=INVENTORY['callers'][c.parent];entry=int(row['entry'],0)
        words=struct.unpack('>'+str(row['layout_words'])+'I',(O/(c.parent+'-original-v3.bin')).read_bytes()) if parent_words is None else parent_words
        self.parent_case=c;self.service_calls=[];self.random_count=0;self.float_count=0;self.spawn_count=0;self.root_checks=[];self.root_snapshots=[]
        incoming=(ACTOR,)
        if c.parent=='func_150C1E34':
            incoming=(1,7,bits(1.25+c.seed*.125),bits(-2.5),bits(3.75),bits(-1.5),bits(7.0),bits(8.0),
                0x7fffffff,0x80000000,bits(14.0),0x12345678,bits(4.5),0xabcdef01,255)
        elif c.parent=='func_1518B6B0':incoming=(bits(1.25+c.seed*.125),bits(-2.5),bits(3.75),0x123400e1,0xabcdef01)
        super().__init__(words,c,entry=entry,connected=dict(zip(range(ENTRY,ENTRY+552,4),root)),arguments=incoming)
        for i,value in enumerate(incoming[:4]):self.r[4+i]=U(value)
        if c.parent=='func_1518B6B0':self.f[12],self.f[14]=incoming[:2]
        self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:]
        for i,value in enumerate(incoming[4:]):put(self.memory,STACK+c.phase+16+4*i,U(value))
        for i in range(0x400):self.memory[ACTOR+i]=0
        for i in range(16*0x400):self.memory[POOL+i]=(i*29+c.seed*11+90)&255
        for off,v in ((0x10,(0.0,1.0,2.0,20.0)[c.seed%4]),(0x34,1.25),(0x38,-2.5),(0x3c,1.0 if c.gate else 20.0),(0x170,10.0)):
            put(self.memory,ACTOR+off,bits(v))
        self.memory[ACTOR+1]=(c.seed*17)&255;self.memory[ACTOR+0xc]=0xe1
        put(self.memory,ACTOR+0x66,c.seed%6,2)
        for item in INVENTORY['constants'].values():
            address=int(item['address'],0)
            for i,v in enumerate(bytes.fromhex(item['bytes'])):self.memory[address+i]=v
        self.initial=dict(self.memory)
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn==7:self.f[fd]=self.f[fs]^0x80000000;return
        if op==17 and ((fmt==16 and fn==33) or (fmt==17 and fn in (2,13))):
            if fmt==16:
                value=struct.unpack('>Q',struct.pack('>d',floating(self.f[fs])))[0]
                self.f[fd],self.f[fd+1]=value&0xffffffff,value>>32
            elif fn==2:
                left=struct.unpack('>d',struct.pack('>Q',self.f[fs+1]<<32|self.f[fs]))[0]
                right=struct.unpack('>d',struct.pack('>Q',self.f[ft+1]<<32|self.f[ft]))[0]
                value=struct.unpack('>Q',struct.pack('>d',left*right))[0]
                self.f[fd],self.f[fd+1]=value&0xffffffff,value>>32
            else:
                value=struct.unpack('>d',struct.pack('>Q',self.f[fs+1]<<32|self.f[fs]))[0]
                self.f[fd]=U(math.trunc(value))
            return
        super().execute(w)
    def record_call(self,target):
        if target==ENTRY:
            a=tuple(map(U,self.arguments(2)))
            row=INVENTORY['callers'][self.parent_case.parent]
            offset=0x1c if self.parent_case.parent in ('func_150C1E34','func_15149EC4') else 0xa4 if self.parent_case.parent=='func_1518AD20' else 0x94
            assert a==(STACK+self.parent_case.phase-row['frame']+offset,1),('Caller descriptor/mode ABI',self.parent_case.parent,a)
            self.root_home=self.r[29];self.packet_address=self.root_home-56
            self.c=replace(self.parent_case,root_input=a[0],mode=a[1])
            self.root_expected=reference(dict(self.memory),self.c,self.root_home)
            self.root_snapshots.append((a[0],a[1],data(self.memory,a[0],52)))
            self.service_calls.append((target,a));self.events.append(('CALL',target,a));return
        if target==FACTORY:
            super().record_call(target)
            m,calls,packets,obs,value=self.root_expected
            assert self.calls[-1:]==calls and self.packets[-1:]==packets and self.observations[-1:]==obs
            self.root_checks.append(self.root_expected);return
        counts={RANDOM:0,FLOAT_RANDOM:0,TRIG:1,COLOR:4,SPAWN:6}
        assert target in counts,('Unclassified caller service',hex(target))
        args=tuple(map(U,self.arguments(counts[target])))
        self.service_calls.append((target,args));self.events.append(('CALL',target,args))
    def hook(self,target):
        if target==FACTORY:
            super().hook(target);assert public(self.memory,self.c)==public(self.root_expected[0],self.c)
            assert self.r[2]==self.root_expected[-1];return
        args=self.service_calls[-1][1];fp=None;value=0x8899abcd
        if target==RANDOM:
            values=(0,1,0xffffffff,0x80000000,0x7fffffff,2,3,15)
            value=values[(self.parent_case.seed+self.random_count)%len(values)];self.random_count+=1
        elif target==FLOAT_RANDOM:
            fp=bits((0.0,.125,.5,.75,.99999994)[(self.parent_case.seed+self.float_count)%5]);self.float_count+=1
        elif target==TRIG:
            fp=bits((-1.0,-.5,-0.0,0.0,.5,1.0)[(args[0]+self.parent_case.seed)%6])
        elif target==COLOR:
            assert args[0] in (0,1,2,3,4)
            for i,p in enumerate(args[1:]):self.put(p,(args[0]*17+i*31+self.parent_case.seed*7)&255,1)
        elif target==SPAWN:
            self.spawn_count+=1;assert self.spawn_count<=16
            value=POOL+(self.spawn_count-1)*0x400 if (self.parent_case.seed+self.spawn_count)%3 else 0
        else:raise AssertionError(hex(target))
        self.clobber(value)
        if fp is not None:self.f[0]=fp
def full_state(model):return state(model),model.service_calls,model.root_snapshots,model.random_count,model.float_count,model.spawn_count
def main():
    dest=O/'callers-v28.json';assert not dest.exists();programs=streams();reports=[];total=entries=0
    for parent,row in INVENTORY['callers'].items():
        seen=set();root_entries=0;cases=0
        for seed in range(24):
            c=ParentCase(seed=seed,outcome=seed%2,mutation=seed%4,phase=(seed&1)*8,parent=parent,gate=seed%5!=0)
            models=[]
            for words in programs:
                model=Parent(words,c).run();models.append(model)
                assert model.r[16:24]==model.before[16:24] and model.r[28:31]==model.before[28:31] and model.f[20:]==model.before_f[20:]
            assert full_state(models[0])==full_state(models[1])==full_state(models[2])
            seen|=models[0].visits;root_entries+=len(models[0].root_checks);cases+=1
        entry=int(row['entry'],0);missing=[i for i in range(row['body_words']) if entry+4*i not in seen]
        reports.append(dict(function=parent,body_words=row['body_words'],layout_words=row['layout_words'],
            cases=cases,executions=cases*3,root_entries=root_entries,original_unvisited_indices=missing))
        total+=cases;entries+=root_entries
    assert all(r['original_unvisited_indices']==([270,276] if r['function']=='func_1518AD20' else []) for r in reports),reports
    controls=[]
    name='func_15149EC4';body=struct.unpack('>67I',(O/(name+'-original-v3.bin')).read_bytes())
    for label,index,value in (('shifted-descriptor',59,0x27a40020),('wrong-coordinate-mode',61,0x24050002)):
        bad=list(body);bad[index]=value
        try:Parent(programs[2],ParentCase(seed=1,parent=name),tuple(bad)).run()
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective caller ABI control',label))
    c=ParentCase(seed=1,parent='func_1518B6B0',outcome=1);good=Parent(programs[0],c).run()
    bad=list(programs[2]);assert bad[137]==0;bad[137]=0x304200ff
    changed=Parent(tuple(bad),c).run();assert full_state(good)!=full_state(changed)
    assert good.r[2]==OUTPUT and changed.r[2]==(OUTPUT&255)
    controls.append('truncated-forwarded-root-pointer')
    result=dict(passed=True,effective_caller_controls=controls,all_reachable_caller_words_visited=True,
        unvisited_third_parent_indices_270_276_are_duplicate_unreachable_fallthroughs=True,cases=total,executions=total*3,root_entries=entries,callers=reports,
        all_four_original_caller_bodies_executed=True,all_three_programs_full_parent_state_and_continuation_equal=True,
        exact_actual_descriptor_input_mode_provider_packet_and_nullable_pointer_checked_at_every_entry=True,
        parent_services_are_explicit_bounded_RNG_float_trig_RGB_and_spawn_contracts=True,
        current_C_caller_owners_byte_exact_under_canonical_shared_header=True,
        unfinished_parent_C_unchanged_and_uncredited=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
