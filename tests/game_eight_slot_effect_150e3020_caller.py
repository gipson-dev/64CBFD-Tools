"""Execute all four complete original wrappers with the candidate constructor."""
import json,struct
from tools.experiments import game_eight_slot_effect_150e3020_match as p
from tools.tests import game_eight_slot_effect_150e3020_reference as ref
from tools.tests.game_eight_slot_effect_150e3020_guest import Machine,words,snapshot

DISTANCE,AUDIO = 0x150AD9A0,0x1000FA64
FLOATS,COORDS = 0x90000,0x91000
WRAPPERS = ((0x150E3208,0x150E32D0),(0x150E32D0,0x150E3340),(0x150E3340,0x150E33CC),(0x150E3414,0x150E3514))

def distance(c):return (1,17,100003,0x7FFFFFFF)[c.seed%4]
def audio_handle(c):return(0x8001+c.seed*137)&65535

def inputs(c,kind):
    a=ref.arguments(c)
    if kind==0:return(*a[:7],(3,7,31,60)[c.seed%4])
    if kind==1:return(*a[:3],a[8],a[6],a[7])
    if kind==2:return(FLOATS,COORDS,a[12],a[13])
    return(*a[:3],*a[3:6],a[8],a[6],a[7])

def projected(c,kind,params):
    a=ref.arguments(c)
    if kind==0:
        sample=ref.floating(ref.bits(float(distance(c))))
        divisor=ref.floating(ref.bits(float(params[7])))
        return(*params[:7],ref.bits(sample/divisor),0,0,0,0,0,0xFFFFFF9D)
    if kind==1:return(*params[:3],0,0,0,params[4],params[5],params[3],0,0,0,0,0xFFFFFF9D)
    if kind==2:return(*a[:3],*a[:3],26,ref.bits(10.),0,*a[9:12],params[2],ref.U(ref.H(params[3])))
    return(*params[3:6],0,0,0,params[7],params[8],params[6],*(ref.bits(float(ref.signed(v)))for v in params[:3]),0,0xFFFFFF9D)

class CallerMachine(Machine):
    def record_call(self,target):
        if target in(DISTANCE,AUDIO):
            args=tuple(self.arguments(3 if target==DISTANCE else 12));self.calls.append((target,args));self.events.append(('CALL',target,args))
        else:super().record_call(target)

    def hook(self,target):
        if target==ref.ALLOCATE:return super().hook(target)
        assert target in(DISTANCE,AUDIO)
        value=distance(self.case)if target==DISTANCE else audio_handle(self.case)
        if target==AUDIO:
            ref.put(self.memory,ref.MARK,2)
            if self.case.seed&1:self.memory[ref.EFFECT+0x48]=255
        for i in range(4 if target==DISTANCE else 12):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=ref.U(value)

def main():
    rom_path=p.R/'conker/conker.us.bin';assert p.sha(rom_path)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];rom=rom_path.read_bytes()
    names=('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o');count=0;visited={entry:set()for entry,_ in WRAPPERS}
    for kind,(entry,end)in enumerate(WRAPPERS):
        raw=rom[entry-0x15000000+0x2D4B0:end-0x15000000+0x2D4B0];assert len(raw)==end-entry;(p.O/('original-wrapper-%08x.bin'%entry)).write_bytes(raw)
        for seed in range(12):
            for outcome in(0,1):
                for mask in(0,0x7F,255):
                    c=ref.Case(seed,mask,outcome,seed%3,8*(seed&1));params=inputs(c,kind);args=projected(c,kind,params);initial=ref.fixture(c,params)
                    for i in range(3):ref.put(initial,FLOATS+4*i,ref.arguments(c)[9+i]);ref.put(initial,COORDS+4*i,ref.arguments(c)[i])
                    expected,calls,value=ref.reference(initial,c,args);calls=[(ref.ENTRY,args)]+calls
                    if kind==0:calls.insert(0,(DISTANCE,tuple(ref.U(params[i]-params[i+3])for i in range(3))))
                    if kind==3 and outcome:
                        audio_args=(0x2D0,*(ref.U(ref.H(v))for v in params[:3]),0x5DC0,0x1770,0x3E8,0x150E33CC,0,0,0,0)
                        calls.append((AUDIO,audio_args));ref.put(expected,ref.MARK,2)
                        if seed&1:expected[ref.EFFECT+0x48]=255
                        ref.put(expected,ref.EFFECT+0x4A,audio_handle(c),2)
                    answer=0 if not outcome else expected[ref.EFFECT+0x48]+1;states=[]
                    for name in names:
                        connected=dict(zip(range(ref.ENTRY,ref.ENTRY+488,4),words(name)))
                        m=CallerMachine(list(struct.unpack('>'+str(len(raw)//4)+'I',raw)),initial,c,entry=entry,connected=connected,args=params);m.run()
                        assert ref.public(m.memory)==ref.public(expected),(kind,c,name,'RAM')
                        assert m.calls==calls,(kind,c,name,'ABI',m.calls,calls)
                        assert m.r[29]==ref.STACK+c.phase
                        for reg in(*range(16,24),30,31):assert m.r[reg]==m.before[reg],(kind,c,name,reg)
                        if kind!=2:assert m.r[2]==answer,(kind,c,name,m.r[2],answer)
                        visited[entry]|={va for va in m.visits if entry<=va<end};states.append(snapshot(m,None))
                    assert all(s==states[0]for s in states[1:]);count+=1
    report=dict(function=p.FN,complete_original_wrappers=4,cases=count,executions=4*count,all14_projected_argument_lanes_checked=True,signed_halfword_sentinel_and_selector_checked=True,all_original_return_and_void_contracts=True,original_wrapper_words_reached={hex(entry):dict(reached=len(visited[entry]),words=(end-entry)//4)for entry,end in WRAPPERS},audio_handle_and_post_audio_slot_reload_checked=True,allocation_distance_and_audio_contract_stubs_only=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
