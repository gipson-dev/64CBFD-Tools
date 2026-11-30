from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Execute the restored nonlocal exit and its actual interpreter epilogue."""
import itertools,json,struct
from tools.tests import game_vm_oscillator_150ae2a0_guest as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
O=g.O;EXIT=0x150ae280;VM=0x150adaf0;EPILOGUE=0x150ae0ac;SAVED=0x800d3858;RETURN=0xdead1000
REGS=(31,*range(16,24),28,30)

def stream(kind):
    if kind=='original':
        return (O/'original-owner.bin').read_bytes()[:1936],(O/'original-exit-slot.bin').read_bytes()[:24]
    path=O/{'raw':'qualified-owner.o','generic':'replay-proposed-generic.o','generated':'replay-proposed-generated.o'}[kind]
    return g.bound(path,'func_150ADAF0'),g.bound(path,'func_150AE280')

class Unwind(FactoryOracle):
    def __init__(self,vm,exit,seed,phase,context,call):
        self.context=g.STACK+context+phase;self.seed=seed
        memory={g.STACK+i:(i*17+seed*29)&255 for i in range(-2048,2048)}
        for i in range(8):memory[SAVED+i]=0xa5
        g.put(memory,SAVED,self.context)
        self.context_regs=[RETURN]+[0x51000000+seed*0x100+i for i in range(1,11)]
        self.context_f=[0x3f000000+seed*0x100+i for i in range(6)]
        for i,v in enumerate(self.context_regs+self.context_f):g.put(memory,self.context+i*4,v)
        super().__init__(list(struct.unpack('>6I',exit)),memory,g.Case(phase=phase),entry=EXIT,s={},arguments=())
        self.code.update(zip(range(VM,VM+1936,4),struct.unpack('>484I',vm)))
        self.r[2]=g.U(0xa5000000+seed);self.incoming_v0=self.r[2];self.initial=dict(self.memory)
        self.initial_regs=self.r[:];self.initial_f=self.f[:]
        self.stop=RETURN
        if call:
            # The two actual direct call sites have NOP delay slots. Run those
            # JAL windows, then prove their immediate continuations are skipped.
            pc,word=call;self.entry=pc;self.code[pc]=word;self.code[pc+4]=0
        self.code[RETURN]=0;self.code=WindowCode(self.code,self);self.code.ends=(RETURN,)
    def record_call(self,t):assert t==EXIT;self.calls.append((t,()))
    def hook(self,t):raise AssertionError(('Unexpected external',hex(t)))
    def run_to_return(self):
        try:self.run();raise AssertionError('Missing restored return boundary')
        except WindowBoundary as boundary:self.boundary=boundary.args
    def accepted(self):
        expected=dict(self.initial);g.put(expected,SAVED,0)
        assert self.memory==expected and self.r[2]==self.incoming_v0
        assert all(self.r[r]==v for r,v in zip(REGS,self.context_regs))
        assert all(self.f[20+2*i]==v for i,v in enumerate(self.context_f)),(self.f[20:],self.context_f)
        assert all(self.f[i]==self.initial_f[i]for i in range(32)if i not in range(20,32,2))
        assert self.r[29]==self.context+72 and self.r[31]==RETURN and self.current_pc==0x150ae0f4
        assert EPILOGUE in self.visits and EXIT+20 in self.visits

def main():
    target_packet.prepare()
    kinds=('original','raw','generic','generated');streams=[stream(k)for k in kinds];assert len(set(streams))==1
    rom=(g.R/'conker/conker.us.bin').read_bytes();calls=[]
    for pc,offset in((0x1509f9a8,0xcce58),(0x1509fbb4,0xcd064)):
        w,nop=struct.unpack_from('>2I',rom,offset);assert w>>26==3 and((pc+4)&0xf0000000)|(w&0x3ffffff)*4==EXIT and nop==0;calls.append((pc,w))
    count=0
    for seed,phase,context,call in itertools.product(range(16),(0,8),(-0x180,0x180),(None,*calls)):
        machines=[]
        for vm,exit in streams:
            machine=Unwind(vm,exit,seed,phase,context,call);machine.run_to_return();machine.accepted();machines.append(machine)
        assert all(g.state(m)==g.state(machines[0])for m in machines);count+=1
    vm,exit=streams[0];words=list(struct.unpack('>6I',exit));controls=[]
    changes=[('missing-clear','exit',3,0),('wrong-stack-source','exit',5,0x0120e825),('wrong-stack-increment','vm',(0x150ae0f4-VM)//4,0x27bd0040),('wrong-s0-restore','vm',(0x150ae0b0-VM)//4,0x8fb00008),('wrong-f20-restore','vm',(0x150ae0d8-VM)//4,0xc7b40030)]
    for name,where,index,word in changes:
        a=list(struct.unpack('>484I',vm));b=words[:];(a if where=='vm'else b)[index]=word
        machine=Unwind(struct.pack('>484I',*a),struct.pack('>6I',*b),3,8,0x180,calls[0]);failed=False
        try:machine.run_to_return();machine.accepted()
        except(KeyError,AssertionError)as error:
            assert 'opcode'not in str(error).lower();failed=True
        assert failed,name;controls.append(name)
    q=dict(cases=count,executions=count*4,actual_direct_caller_JAL_windows=2,all_four_streams_machine_state_and_trace_equal=True,saved_contexts_both_sides_and_stack_phases=True,global_cleared=True,branch_delay_replaces_stack=True,restored_GPRs=list(REGS),restored_even_FPRs=list(range(20,32,2)),saved_RA_return_not_immediate_caller=True,incoming_V0_preserved=True,effective_controls=controls,complete_interpreter_semantics_claimed=False,handwritten_C_credit=0,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-unwind-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
