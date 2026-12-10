"""Actual seventy-word factory, byte copy and both complete original callers."""
from tools.tests.game_actor_burst_150aeeb0_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode
ALLOCATE=0x15147a80;COPY=0x10022ec0;SOUND=0x10010154
OUT=0x50000;PAY=0x60000

@lru_cache(maxsize=1)
def provider_program():
    code={}
    for name,entry in(('func_15147DA0',FACTORY),('memcpy',COPY)):
        data=(O/'providers-v27'/(name+'.bin')).read_bytes();code.update(zip(range(entry,entry+len(data),4),struct.unpack('>'+str(len(data)//4)+'I',data)))
    return code

def expected(initial,c,raw,wrapper):
    v=reference(initial,c,raw);m=dict(initial);m.update(v['memory']);calls=[];copies=[]
    if wrapper:calls.append((ENTRY,(ACTOR if c.present else 0,c.flags)))
    index=0
    for target,args in v['calls']:
        calls.append((target,args))
        if target!=FACTORY:continue
        rp,pp,dp=args[0],args[1],args[11];req,pay,ren=v['packets'][index]
        temp={rp+j:b for j,b in enumerate(req)};temp.update({pp+j:b for j,b in enumerate(pay)});temp.update({dp+j:b for j,b in enumerate(ren)})
        put(temp,rp+16,1);packet_effect(temp,c,dict(request=rp,payload=pp,render=dp),index)
        args2=(rp,72,20,1,0,1,0,0,0,args[13],0);calls.append((ALLOCATE,args2))
        if index!=c.stop:
            at=PAY+index*128;blob=bytes(temp[pp+j]for j in range(32));render=bytes(temp[dp+j]for j in range(32))
            calls.append((COPY,(at,pp,32)));copies.append((at,blob))
            for j,b in enumerate(blob):m[at+j]=b
            for j,b in enumerate((1,3,0,0,0,0)):m[at+32+j]=b
            for j,b in enumerate(render):m[at+40+j]=b
        index+=1
    if wrapper=='func_15171BF4':calls.append((SOUND,(0x69,ACTOR,0x7d00,200,2000)))
    return dict(memory=public(m,c),calls=calls,packets=v['packets'],defined=v['defined'],copies=copies,objects=v['objects'])

class Connected(Machine):
    def __init__(self,words,c,raw=False,wrapper=None,selector=0x13):
        self.wrapper,self.raw,self.c=wrapper,raw,c;self.allocated=0;self.copies=[];self.root_calls=[]
        self.packets=[];self.defined=[];self.service_counts={INTEGER:0,SINE:0,FLOAT:0,FACTORY:0}
        initial=fixture(c);code=provider_program().copy();entry=ENTRY;arguments=(ACTOR if c.present else 0,c.flags)
        for i in range(30):
            for base,size in((OUT+i*512,0x100),(PAY+i*128,0x80)):initial.update({base+j:(j*29+i*11+c.pattern*7+90)&255 for j in range(size)})
            put(initial,OUT+i*512+0x98,PAY+i*128)
        if wrapper:
            data=(O/'inventory-v7'/(wrapper+'.bin')).read_bytes();caller=struct.unpack('>'+str(len(data)//4)+'I',data)
            code.update(zip(range(ENTRY,ENTRY+4*len(words),4),words));words=caller;entry=int(wrapper[5:],16)
            frame=65536-(caller[0]&65535);assert frame in(24,32,40),frame
            self.c=replace(c,phase=c.phase-frame,flags=255 if wrapper=='func_1506F17C'else c.flags&255)
            if wrapper=='func_1506F17C':put(initial,SYMBOLS['D_800D154C'],ACTOR if c.present else 0);arguments=(0x87654321,)
            else:assert c.present;initial[ACTOR+4]=selector;arguments=(ACTOR,c.flags)
        FactoryOracle.__init__(self,words,initial,c,entry=entry,s=SYMBOLS,arguments=arguments,connected=code)
        self.initial=dict(self.memory);self.before_f=self.f[:];self.want=expected(self.initial,self.c,raw,wrapper)
    def record_call(self,target):
        if target==ENTRY:
            a=tuple(self.arguments(2));self.root_calls.append(a);self.calls.append((target,a));self.events.append(('CALL',target,a));return
        if target in self.service_counts:return Machine.record_call(self,target)
        assert target in(ALLOCATE,COPY,SOUND),hex(target)
        a=tuple(self.arguments(11 if target==ALLOCATE else 3 if target==COPY else 5));self.calls.append((target,a));self.events.append(('CALL',target,a))
        if target==COPY:self.copies.append((a[0],bytes(self.memory[a[1]+i]for i in range(a[2]))))
    def hook(self,target):
        if target in(INTEGER,SINE,FLOAT):return Machine.hook(self,target)
        assert target in(ALLOCATE,SOUND),('unexpected bounded provider',hex(target));value=0
        if target==ALLOCATE:
            index=self.allocated;self.allocated+=1
            assert read(self.memory,self.calls[-1][1][0]+16)==1
            packet_effect(self.memory,self.c,homes(self.c,self.raw),index)
            value=0 if index==self.c.stop else OUT+index*512
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
    def verify_connected(self):
        v=self.want
        assert self.calls==v['calls'],(self.wrapper,self.c,'connected calls',self.calls[:20],v['calls'][:20])
        assert self.packets==v['packets']and self.defined==v['defined']and self.copies==v['copies'],(self.wrapper,self.c,'packets/copies')
        assert public(self.memory,self.c)==v['memory'],(self.wrapper,self.c,'connected public')
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        if self.wrapper:assert self.root_calls==[(ACTOR if self.c.present else 0,self.c.flags)]
        return self

def connected_canonical(m):
    state=canonical(m);pub=dict(state[0])
    # Raw render padding has a different physical seed home. Its two copied
    # residue bytes are guest observations, not specified portable C values.
    for i in range(len(m.packets)):
        if i!=m.c.stop:
            for off in(70,71):pub.pop(PAY+i*128+off,None)
    calls=[]
    for target,args in m.calls:
        a=list(args)
        if target==FACTORY:a[0]='request';a[1]='payload';a[11]='render'
        elif target==ALLOCATE:a[0]='request'
        elif target==COPY:a[1]='payload'
        calls.append((target,tuple(a)))
    return(pub,calls,m.defined,m.root_calls,m.r[16:24],m.r[28:31],m.f[20:])

def main():
    import itertools
    dest=O/'connected-v27.json';assert not dest.exists();assert json.loads((O/'providers-v27.json').read_bytes())['passed']
    count=0;seen=set();entries=0;copies=0
    for wrapper,stop,sample,mutate,phase in itertools.product((None,'func_1506F17C','func_15171BF4'),(0,2,29,30),(0,3),(0,1,3),(0,8)):
        c=Case(stop=stop,sample=sample,pattern=sample%3,mutate=mutate,phase=phase,flags=0 if sample==0 else 255)
        models=[Connected(w,c,i==1,wrapper,0x13 if sample==0 else 0x23).run().verify_connected()for i,w in enumerate(streams())]
        a,b,d=models;assert state(a)==state(d)and a.copies==d.copies and a.root_calls==d.root_calls
        assert connected_canonical(a)==connected_canonical(b),(wrapper,c,'raw connected values')
        seen.update(a.visits);count+=1;entries+=len(a.packets)*3;copies+=len(a.copies)*3
    for wrapper in(None,'func_1506F17C'):
        c=Case(present=0,phase=8);models=[Connected(w,c,i==1,wrapper).run().verify_connected()for i,w in enumerate(streams())]
        assert state(models[0])==state(models[2])and connected_canonical(models[0])==connected_canonical(models[1]);count+=1;seen.update(models[0].visits)
    hits={name:sum(entry+4*i in seen for i in range(words))for name,entry,words in(('root',ENTRY,196),('factory',FACTORY,70),('memcpy',COPY,11),('caller11',0x1506f17c,11),('caller43',0x15171bf4,43))}
    assert hits['root']==193 and hits['factory']==70 and hits['memcpy']==11 and hits['caller11']==11,hits
    result=dict(passed=True,cases=count,executions=count*3,actual_factory_entries=entries,actual_memcpy_entries=copies,words_visited=hits,
        both_complete_original_callers_executed_through_actual_root=True,actual70_word_factory_and11_word_copy_executed=True,
        allocator_11_lanes_and_sound_5_lanes_checked=True,request_active_reset_and_success_only_32_byte_payload_render_copies_checked=True,
        packet_mutations_before_actual_copy_and_next_iteration_checked=True,original_normalized_complete_connected_states_equal=True,
        raw_defined_output_and_parent_values_equal_with_render_padding_residue_excluded=True,
        RNG_sine_allocator_and_sound_explicitly_bounded_here=True,unrelated_caller_cases_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
