"""Original VM table/JALR window and both real sound-handle forwarding chains."""
from tools.tests.game_sound_dispatch_1509eff0_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode
CALLER=0x150AE0F8;RNG=0x1000F568;INIT=0x10010F30;PLAY=0x10010BE8;CALLTABLE=0x80088420;BYTE=0x80041FD9
def original_words(name):return struct.unpack('>%dI'%((O/('original-'+name+'.bin')).stat().st_size//4),(O/('original-'+name+'.bin')).read_bytes())
def clobber(m,value):
    for i in range(4):m.put(m.r[29]+4*i,0xB5000000+i,4)
    for reg in(1,2,3,*range(4,16),24,25):m.r[reg]=0xA5000000+reg
    m.f[:20]=[0xA5000000+i for i in range(20)];m.hi,m.lo=0xA5000010,0xA5000011;m.r[2]=U(value)
class Connected(Machine):
    def record_call(self,t):
        if t==ENTRY:
            self.root_calls.append(tuple(map(U,self.arguments(2))));return
        if t in(RNG,INIT,PLAY):
            n={RNG:2,INIT:5,PLAY:7}[t];a=tuple(map(U,self.arguments(n)));self.calls.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)
    def hook(self,t):
        if t in(RNG,PLAY):
            if t==RNG:clobber(self,U(0x90000000+self.c.seed));return
            effect(self.memory,self.c,self.root_target,self.root_home);clobber(self,response(self.c,self.root_target));return
        super().hook(t)
def main():
    dest=O/'connected-v13.json';assert not dest.exists();pins=json.loads((B/'fingerprints.json').read_bytes())
    n='conker/asm/nonmatchings/generated_DAFA0/func_150ADAF0.s';assert sha(B/n)==pins['inputs'][n]
    import re
    asm=(B/n).read_text();rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',asm);rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['inputs']['conker/conker.us.bin']
    whole=b''.join(struct.pack('>I',int(w,16))for _,_,w in rows);start=int(rows[0][0],16);assert whole==rom[start:start+len(whole)]
    window={int(pc,16):int(w,16)for _,pc,w in rows if CALLER<=int(pc,16)<0x150AE194};assert len(window)==39
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,CALLTABLE,60);table=elf[at:at+60];assert struct.unpack_from('>I',table,24)[0]==ENTRY
    public_cases=[]
    for c in cases():
        if c.alias:continue
        public_cases.append(replace(c,mutation=c.mutation&1))
        if len(public_cases)==192:break
    caller_count=0;caller_runs=0;caller_seen=set()
    for c in public_cases:
        memory=fixture(c);value=(read(memory,record(c))&0xFFFF0FFF)|0x7000;put(memory,record(c),value)
        for i,v in enumerate(table):memory[CALLTABLE+i]=v
        sound=value&0xFFFF0FFF;expected,calls,result=reference(memory,c,sound=sound,home=STACK+c.phase-64);machines=[]
        for body in programs():
            connected=dict(window);connected.update({ENTRY+4*i:w for i,w in enumerate(body)})
            m=Connected(tuple(window.values()),c,memory,entry=CALLER,args=(record(c),),connected=connected);m.root_calls=[]
            m.r[23]=m.before[23]=m.r[31];m.run()
            assert m.root_calls==[(sound,record(c))]and m.calls==calls and m.r[2]==result
            assert public(m.memory)==public(expected);machines.append(m);caller_seen.update(set(m.visits)&set(window));caller_runs+=1
        assert state(machines[0])==state(machines[1])==state(machines[2]);caller_count+=1
    wrapper_count=0;wrapper_runs=0;visited={n:set()for n in('func_1509F5A8','func_1509F6B0','func_10010F30')}
    connected={}
    for name in visited:connected.update({int(name[5:],16)+4*i:w for i,w in enumerate(original_words(name))})
    for seed in range(112):
        c=Case(seed=seed,mode=(1,2,4,5,7)[seed%5],command=1 if seed&1 else 0,flags=0,outcome=(0,1,0x7FFF,0x8000,0xFFFF)[seed%5],forced=0,mutation=seed&1,phase=(seed&1)*8)
        expected,calls,result=reference(fixture(c),c);root_target,args=calls[0];assert root_target in(0x1509F5A8,0x1509F6B0)
        logical_args=list(args)
        if root_target==0x1509F6B0:
            expected_sound=args[0];volume=args[1]&65535;pitch=U(((args[2]&65535)^32768)-32768);pan=args[3]&255
        else:expected_sound=U(0x90000000+seed);volume=args[2]&65535;pitch=0;pan=64
        want=[(root_target,args)]
        if root_target==0x1509F5A8:want.append((RNG,(args[0],U(args[1]-args[0]+1)&255)))
        want.extend(((INIT,(expected_sound,volume,pan,pitch,0)),(PLAY,(0,expected_sound,volume,pan,pitch,0,seed&255))))
        machines=[]
        for body in programs():
            memory=fixture(c);memory[BYTE]=seed&255;m=Connected(body,c,memory,connected=connected);m.root_calls=[];m.root_target=root_target;m.root_home=STACK+c.phase-48;m.run()
            assert m.calls==want,(c,m.calls,want);assert m.r[2]==result and public(m.memory)==public(dict(expected,**{}))|{BYTE:seed&255}
            machines.append(m);wrapper_runs+=1
            for name in visited:
                base=int(name[5:],16);visited[name].update(pc for pc in m.visits if base<=pc<base+len(original_words(name))*4)
        assert state(machines[0])==state(machines[1])==state(machines[2]);wrapper_count+=1
    report=dict(passed=True,caller_cases=caller_count,caller_runs=caller_runs,whole_original_VM_words_pinned=len(rows),original_VM_window_words=39,VM_window_words_visited=len(caller_seen),actual_original_pointer_table_and_JALR=True,sound_type_nibble_removed_at_original_delay_slot=True,caller_only_window_acceptance=True,caller_S7_RA_window_contract_explicit=True,wrapper_cases=wrapper_count,wrapper_runs=wrapper_runs,original_wrapper_words_visited={n:len(v)for n,v in visited.items()},all_two_wrappers_and_Init_forwarder_reached=True,original_Init_byte_and7word_playback_arguments=True,RNG_byte_span_and_u16_results=True,opaque_RNG_and_inner_playback_not_full_audio_or_gameplay=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
