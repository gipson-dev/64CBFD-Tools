"""Pin the real registration and execute both constructor caller windows.

This establishes newly constructed records from the two observed call sites,
not arbitrary forged/modified records or the complete surrounding parents.
"""
from tools.experiments.game_double_bank_quad_renderer_1510e120_match import *
from dataclasses import dataclass
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition

CTOR,FACTORY=0x1510D970,0x15167A68
OWNER,RECORD,EXISTING=0x30000,0x50000,0x60000
U=lambda x:x&0xFFFFFFFF
@dataclass(frozen=True)
class Case:
    window:int=0
    identity:int=0
    existing:int=0
    allocated:int=1
    phase:int=0
    seed:int=0

class Code(WindowCode):
    def __getitem__(self,pc):
        if pc==self.owner.continuation and self.owner.entry_saved is not None:
            m=self.owner;assert tuple(m.r[j]for j in(*range(16,24),28,29,30))==m.entry_saved
            assert m.r[31]==pc;m.return_observed=True
        return super().__getitem__(pc)

class Constructor(FactoryOracle):
    def __init__(self,words,ctor,c,entry,finish,continuation):
        memory={STACK+i:(i*17+165)&255 for i in range(-1024,256)}
        for p,n in ((OWNER,0x400),(RECORD,0x13A)):
            memory.update({p+i:(i*29+90)&255 for i in range(n)})
        put(memory,OWNER+(0x2D4 if c.window==0 else 0x94),EXISTING if c.existing else 0);memory[OWNER+4]=c.identity
        super().__init__(words,memory,c,entry=entry,s={},arguments=(0,0,0,0),connected={CTOR+4*i:w for i,w in enumerate(ctor)})
        self.r[17]=OWNER;self.code=Code(self.code,self);self.code.ends=(finish,);self.continuation=continuation;self.entry_saved=None;self.root_args=None;self.factory_args=None;self.return_observed=False
    def record_call(self,t):
        assert t in(CTOR,FACTORY),hex(t);a=tuple(map(U,self.arguments(5 if t==CTOR else 6)));self.calls.append((t,a))
        if t==CTOR:
            self.root_args=a;self.entry_saved=tuple(self.r[j]for j in(*range(16,24),28,29,30));assert self.r[31]==self.continuation
        else:
            self.factory_args=a;assert a==(0x4B,0,0x128 if self.case.window==0 else 0x13A,1,255,1),a
    def hook(self,t):
        assert t==FACTORY
        for i in range(4):put(self.memory,self.r[29]+4*i,0xB5000000+i)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
        self.f[:20]=[0xA5000000+j for j in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=RECORD if self.case.allocated else 0

def hits(blob,needle):
    out=[];at=blob.find(needle)
    while at>=0:
        if at%4==0:out.append(at)
        at=blob.find(needle,at+1)
    return out

def main():
    dest=O/'inventory-v25.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    entry=0x1510E120;assert hits(rom,struct.pack('>I',entry))==[0x230EAC]
    assert not hits(rom,struct.pack('>I',0x0C000000|((entry>>2)&0x3FFFFFF)))
    assert hits(rom,struct.pack('>I',0x0C000000|((CTOR>>2)&0x3FFFFFF)))==[0x597C0,0x141290]
    assert not hits(rom,struct.pack('>I',CTOR))
    elf=(B/'conker/build/conker.us.elf').read_bytes();desc=SYMBOLS['D_8008B4A8']+75*52;assert desc==0x8008C3E4 and desc+8==0x8008C3EC
    registration=rom[0x230EA4:0x230ED8];assert len(registration)==52 and int.from_bytes(registration[8:12],'big')==entry and registration[48]==1
    at=elf_slot_offset(elf,desc,52);assert elf[at:at+52]==registration
    caller=rom[0x1949A8:0x194F18];obj=B/'conker/build/src/game_1944C0.c.o'
    assert struct.pack('>348I',*bound_blob(*payload(obj,'func_151674F8'),SYMBOLS))==caller
    (O/'original-parent-v25.bin').write_bytes(caller)
    original=rom[0x13AE20:0x13AF34];ctor=struct.unpack('>69I',original)
    assert struct.pack('>69I',*bound_blob(*payload(B/'conker/build/src/game/generated_13AE20.c.o','func_1510D970'),SYMBOLS))==original
    assert ctor[2]==0xAFA40030 and ctor[43]==0x8FA90030 and ctor[46]==0xA0490120
    source=definition((B/'conker/src/game/generated_13AE20.c').read_text(),'func_1510D970');assert 'record[0x120] = kind;'in source
    windows=[(0x1502C2DC,0x5978C,18,0x1502C33C,0x1502C318),(0x15113DC8,0x141278,10,0x15113E08,0x15113DE8)]
    count=0;invocations=0;seen=set();combinations=set()
    cases=[Case(0,i,e,a,p)for i in range(256)for e in(0,1)for a in(0,1)for p in(0,8)]+[Case(1,0,e,a,p)for e in(0,1)for a in(0,1)for p in(0,8)]
    for c in cases:
        entry,offset,n,finish,continuation=windows[c.window];ws=struct.unpack_from('>%dI'%n,rom,offset);m=Constructor(ws,ctor,c,entry,finish,continuation)
        try:m.run()
        except WindowBoundary:pass
        else:raise AssertionError('Caller window did not reach its real boundary')
        slot=OWNER+(0x2D4 if c.window==0 else 0x94)
        if c.existing:assert m.root_args is None and read(m.memory,slot)==EXISTING
        else:
            args=(0,OWNER,2 if c.identity==0x4D else 0,0,int(c.identity==0x4D))if c.window==0 else(1,OWNER,0,1,0)
            assert m.root_args==args and m.return_observed,(c,m.root_args,args)
            assert read(m.memory,slot)==(RECORD if c.allocated else 0)
            if c.allocated:
                assert m.memory[RECORD+0x120]==c.window and m.memory[RECORD+0x121]==args[2]and m.memory[RECORD+0x124]==args[4]
                combinations.add((c.window,args[2],args[3],args[4]))
            invocations+=1
        seen|={p for p in m.visits if CTOR<=p<CTOR+276};count+=1
    assert len(seen)==69 and count==2056
    row=dict(passed=True,root_indirect_registration='D_8008B4A8[75].draw',root_registered_address='8008C3EC',root_registered_ROM='230EAC',actual_descriptor_bytes=52,actual_descriptor_mode=1,root_direct_JALs=0,root_aligned_literal_pointers=1,constructor_direct_JALs=2,constructor_aligned_literal_pointers=0,connected_constructor_caller_cases=count,constructor_invocations=invocations,complete_original_constructor_words=69,all69_constructor_words_reached=True,both_null_existing_and_allocation_failure_success_paths=True,all256_first_parent_type_bytes=True,newly_constructed_kinds=[0,1],observed_constructor_parameters=sorted(combinations),caller_windows_words=[18,10],complete348_word_parent_still_literal_and_unchanged=True,root_JALR_sites=['151677F8','151678B0'],registration_SHA256=hashlib.sha256(registration).hexdigest(),constructor_SHA256=hashlib.sha256(original).hexdigest(),parent_SHA256=hashlib.sha256(caller).hexdigest(),constructor_source_SHA256=hashlib.sha256(source.encode()).hexdigest(),active_native_input_precondition='Inactive record, or active valid factory record of kind0/1',forged_active_other_kinds_not_defined_portable_C=True,source_installed=False,matching_credit=0,scope=__doc__)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
