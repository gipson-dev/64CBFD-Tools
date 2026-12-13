"""Real GNU relocation carries, stale guards, pool rejection and literal faults."""
from tools.tests.game_radial_burst_1514ab5c_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
class GuestBreak(Exception):pass
class TrapOracle(Oracle):
    def execute(self,w):
        if w==0x0007000D:raise GuestBreak
        if w>>26==0 and w&63==27 and self.r[w>>16&31]==0:
            # DIVU by zero has no C contract. Use one explicit private HI/LO
            # choice solely to reach the original compiler's explicit break 7.
            self.hi=self.r[w>>21&31];self.lo=0xFFFFFFFF;return
        super().execute(w)

def state(m):return(m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.packets,m.trace,m.current_pc,m.delay_of)
def main():
    dest=O/'links-v13b.json';assert not dest.exists();raw,truth=streams();fit=tuple(bound_blob(*payload(O/'selected-v11-generated.o',FN),SYMBOLS));assert fit==truth
    names=sorted({n for obj in(RAW,O/'original-v11.o',O/'selected-v11-generated.o')for rr in payload(obj,FN)[1].values()for _,n in rr})
    links=0
    for j,low in enumerate((0,0x7FF8,0x7FFC,0x8000,0xFFF8)):
        anchors={n:(0x15400000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(names)}
        anchor=0x80400000+low;anchors['.rodata']=anchors['D_800A57B0']=anchor
        for i,n in enumerate(CONSTANTS):anchors[n]=anchor+4*i
        result=[]
        for label,obj in(('raw',RAW),('original',O/'original-v11.o'),('generated',O/'selected-v11-generated.o'),('generic',O/'selected-v11-generic.o')):
            code,fns,rs=parse_object(obj);mapped={at:[(k,'D_800A57B0' if n=='.rodata' else n)for k,n in rr]for at,rr in rs.items()};text,missing=emit_function(code,fns[FN],mapped,FN,anchors);assert not missing
            ob=assemble(text,'rebase-v13b-%d-%s'%(j,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS { . = 0x1514AB5C; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()if n!='.rodata'))
            # emit_function renders symbols with absolute addresses, including
            # a .rodata section binding; GNU still independently links relocs.
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            blob=sections(elf)['.text'][1][:576];assert blob==struct.pack('>144I',*bound_blob(*payload(obj,FN),anchors));result.append(blob);links+=1
        assert result[1]==result[2]==result[3];certificate(struct.unpack('>144I',result[0]),struct.unpack('>144I',result[1]))
    stale=[];data,refs=payload(RAW,FN)
    for i in(32,33,57,58,59):
        b=bytearray(data);b[i*4+3]^=1;ob=assemble(assembly(bytes(b),refs,FN),'stale-v13b-%d'%i)
        for generic in(False,True):
            try:emit(BASE,generic,GUARDS,{FN:ob})
            except ValueError:stale.append([i,generic])
            else:raise AssertionError('stale guard accepted')
    cuts=0
    for c in(Case(count=0),Case(count=1),Case(count=2,mode=1,phase=8)):
        full=check(truth,c)
        for cut in range(full.all_accesses):
            pair=[]
            for ws in(truth,fit):
                m=Oracle(ws,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('missing access fault')
                pair.append(state(m))
            assert pair[0]==pair[1];cuts+=1
    traps=0
    for count,phase in itertools.product((1,2),(0,8)):
        pair=[]
        for ws in(raw,truth,fit):
            m=TrapOracle(ws,Case(count=count,lifetime_range=-1,phase=phase))
            try:m.run()
            except GuestBreak:pass
            else:raise AssertionError('missing break7')
            assert m.current_pc==ENTRY+4*114 and not m.packets;pair.append(state(m));traps+=1
        assert pair[1]==pair[2];assert pair[0][:8]+pair[0][9:]==pair[1][:8]+pair[1][9:]
    rom=(C/'conker.us.bin').read_bytes();pins=[];elf=(B/'conker/build/conker.us.elf').read_bytes()
    for name in('func_150ADA20','func_150ADA68','func_151423D8','func_15149550'):
        va=SYMBOLS[name];hits=[r for _,n,r,_ in symbol_rows(elf)if n==name];assert len(hits)==1
        size=hits[0][2];off=va-0x15000000+0x2D4B0;orig=rom[off:off+size];at=elf_slot_offset(elf,va,size)
        pins.append(dict(name=name,VA=hex(va),current_words=size//4,original_current_prefix_exact=elf[at:at+size]==orig,original_prefix_SHA256=hashlib.sha256(orig).hexdigest(),full_helper_execution_claimed=False))
    callers=[];pointers=[];target=0x151A743C
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom[:len(rom)//4*4])):
        at=i*4
        if w==target:pointers.append(hex(at))
        if w>>26 in(2,3)and ((w&0x3FFFFFF)<<2)==(target&0xFFFFFFF):callers.append(hex(at))
    row=dict(passed=True,GNU_rebased_links=links,low_halves=['0','7FF8','7FFC','8000','FFF8'],literal_base_and_seven_named_slot_relations_preserved=True,effective_stale_guards=stale,original_fitted_literal_access_cut_pairs=cuts,raw_fault_prefix_identity_claimed=False,explicit_original_break7_runs=traps,all144_words_including_trap_exercised=True,division_by_zero_native_excluded=True,providers=pins,parent_aligned_pointer_ROM=pointers,parent_aligned_jump_candidates_ROM=callers,physical_caller117words_fixed=True,creator_boundary_explicit_and_no_full_runtime_claim=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
