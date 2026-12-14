"""Audit final relocations at independent layouts, including alias-end carry edges."""
from tools.tests.game_player_reset_150006e0_match_qualify import *
def main():
    dest=O/'links-v15.json';assert not dest.exists()
    objs=(RAW,O/'original-v13c.o',O/'selected-v13c-layout.o')
    names={n for p in objs for rows in parse_object(p)[2].values() for _,n in rows}
    funcs={n for p in objs for rows in parse_object(p)[2].values() for kind,n in rows if kind=='R_MIPS_26'}
    observations=[]
    for layout,low in enumerate((0,0x7ff4,0x7ffc,0x8000,0xfffc)):
        syms=dict(SYMBOLS)
        for i,n in enumerate(sorted(names)):syms[n]=(0x15700000 if n in funcs else 0x80700000)+i*0x10000+low
        for old,new,delta in (('D_800D9B78','D_800D9B84',12),('D_800D9B88','D_800D9B8B',3)):syms[new]=syms[old]+delta
        images=[];models=[]
        for j,p in enumerate(objs):
            offset=parse_object(p)[1][FN]['value'];script=O/('link-v15-%d-%d.ld'%(layout,j));script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%(ENTRY-offset)+'\n'.join(n+' = 0x%X;'%syms[n] for n in sorted(names))+'\n')
            elf=script.with_suffix('.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True);script.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,600);images.append(struct.unpack('>150I',data[at:at+600]));models.append(tuple(bound_blob(*payload(p,FN),syms))[:150])
        assert images[1]==images[2] and models[1]==images[1] and models[2]==images[2]
        # This is a diagnostic of unnormalized compiler relocations, not an
        # assertion that every hypothetical raw image already has correct pairs.
        raw=[i for i,(a,b) in enumerate(zip(images[0],images[1])) if a!=b]
        predicted=[i for i,(a,b) in enumerate(zip(models[0],images[0])) if a!=b]
        observations.append(dict(layout=layout,low=hex(low),original_padded_complete150_equal=True,raw_original_diff_words=raw,raw_model_GNU_diff_words=predicted))
    row=dict(passed=True,GNU_links=15,independent_layouts=5,all_final150_words_original_equal=True,alias_groups_transported_together=True,raw_carry_diagnostic=observations,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
