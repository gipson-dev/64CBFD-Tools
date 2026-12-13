"""Make the 4-byte-aligned callback VMA explicit in every GNU rebase."""
from tools.tests.game_menu_frame_opacity_150b6e3c_match_objects import *

def main():
    dest=O/'link-addresses-v24b.json';assert not dest.exists()and json.loads((O/'objects-v24.json').read_bytes())['passed']
    original={};corrected=[];keys=sorted({n for refs in payload(ORIGINAL,FN)[1].values()for _,n in refs})
    for j,low in enumerate((0,0x7F80,0x8000,0xFF80)):
        anchors={n:0x80400000+i*0x10000+low for i,n in enumerate(keys)};linked={}
        for label,obj in(('original',ORIGINAL),('derived',O/'derived-target-v24.o'),('generic',O/'selected-v24-generic.o'),('generated',O/'selected-v24-generated.o'),('raw',RAW)):
            old=O/('link-v24-%d-%s.elf'%(j,label));original[old.name]={n:r[1]for _,n,r,_ in symbol_rows(old.read_bytes())if n==FN}[FN]
            ob=O/('link-v24-%d-%s.o'%(j,label));ld=O/('link-v24b-%d-%s.ld'%(j,label));elf=ld.with_suffix('.elf');assert not ld.exists()and not elf.exists()
            ld.write_text('SECTIONS { .text 0x150B6E3C : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);ld.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            symbols={n:r[1]for _,n,r,_ in symbol_rows(elf.read_bytes())if n};assert symbols[FN]==0x150B6E3C,(label,hex(symbols[FN]))
            linked[label]=sections(elf)['.text'][1][:608];assert linked[label]==struct.pack('>152I',*bound_blob(*payload(obj,FN),anchors));corrected.append(dict(file=elf.name,function_VA=hex(symbols[FN]),SHA256=sha(elf)))
        assert len({v for n,v in linked.items()if n!='raw'})==1
    row=dict(passed=True,original_link_symbol_addresses={n:hex(v)for n,v in original.items()},fresh_exact_callback_VMA_links=len(corrected),callback_VA='0x150B6E3C',explicit_SUBALIGN4=True,all_fitted_original_and_derived_bytes_equal=True,raw_rebases_equal_own_independent_bindings=True,original_relocations_whole_owner_and_stale_guard_evidence_reused_under_unchanged_objects=True,rows=corrected)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('rows','original_link_symbol_addresses')}),flush=True)

if __name__=='__main__':main()
