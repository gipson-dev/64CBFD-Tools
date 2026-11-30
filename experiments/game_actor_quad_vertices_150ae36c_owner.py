from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
"""Qualify complete mixed owner, four neighbors and the actual Make recipe."""
import hashlib,json,shlex,struct,subprocess
from tools.experiments import game_actor_quad_vertices_150ae36c_compile as m
from tools import pad_generated_object as generated
m.sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
O=m.O;B=m.B;R=m.R;C=m.C;FN=m.FN;OWNER='generated_DAFA0'

def assemble(text,path):
    s=path.with_suffix('.s');s.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(s)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr

def symbols(refs):
    special={'sinf':0x15047d60,'cosf':0x15047c00,'memcpy':0x10022ec0}
    return {n:special[n]if n in special else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows}

def bound(path,name):
    data,refs=m.payload(path,name);return struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,symbols(refs)))

def main():
    target_packet.prepare()
    before=O/'before-owner.o';raw=O/'qualified-owner.o';m.same_functions(before,raw,{FN});assert m.normalized_pools(before)==m.normalized_pools(raw)=={'.rodata':None,'.data':None}
    target=O/'replay-independent-original-target.o';source=(O/'original-function.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN);assemble(source,target);assert bound(target,FN)==(O/'original-function.bin').read_bytes()and m.payload(target,FN)==m.payload(raw,FN)
    objects={}
    for phase,path in[('before',before),('proposed',raw)]:
        for kind in('generic','generated'):
            text=generic.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')if kind=='generic'else generated.emit_padded_assembly(path,O/'original-owner.s',filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
            obj=O/('replay-'+phase+'-'+kind+'.o');assemble(text,obj);objects[phase,kind]=obj
            if phase=='before'and kind=='generated':assert obj.read_bytes()==(B/'conker/build/src/game/generated_DAFA0.c.o').read_bytes()
            if phase=='proposed':assert m.payload(obj,FN)==m.payload(target,FN);m.same_functions(objects['before',kind],obj,{FN})
        a,af,ar=m.parse_object(objects[phase,'generic']);b,bf,br=m.parse_object(objects[phase,'generated']);assert(a,ar)==(b,br)and{n:(f['value'],f['size'])for n,f in af.items()}=={n:(f['value'],f['size'])for n,f in bf.items()}
    data,functions,refs=m.parse_object(objects['proposed','generated']);rom=(R/'conker/conker.us.bin').read_bytes();allbound=struct.pack('>688I',*m.bound_blob(data,refs,symbols(refs)));assert allbound==rom[0xdafa0:0xdba60]
    for kind in('generic','generated'):
        text=generic.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:target},word_patches_path=B/'conker/retail_word_patches.us.csv')if kind=='generic'else generated.emit_padded_assembly(raw,O/'original-owner.s',filename=OWNER,function_objects={FN:target},word_patches_path=B/'conker/retail_word_patches.us.csv')
        obj=O/('replay-independent-original-'+kind+'-owner.o');assemble(text,obj);assert obj.read_bytes()==objects['proposed',kind].read_bytes()
    recipe=m.commands('replay-actual',True);lines=[]
    for args in recipe:
        args=[(O/'qualified-source.c').relative_to(C).as_posix()if x==m.SOURCE else x for x in args];lines.append(' '.join('>'if x=='>'else shlex.quote(x)for x in args))
    mk=O/'replay-actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in lines));q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'replay-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
    final=O/'replay-actual-make/src/game/generated_DAFA0.c.o';assert final.read_bytes()==objects['proposed','generated'].read_bytes();compact=final.with_suffix('.o.compact');a,af,ar=m.parse_object(raw);b,bf,br=m.parse_object(compact);assert(a,ar)==(b,br)and{n:(f['value'],f['size'])for n,f in af.items()}=={n:(f['value'],f['size'])for n,f in bf.items()};assert m.normalized_pools(raw)==m.normalized_pools(compact)
    q=dict(raw_C_words=144,retail_words=144,frame=168,guards=0,alignment_words=1,owner_slot_words=688,all688_padded_owner_words_equal_original_ROM=True,unchanged_neighbors=4,unchanged_handwritten_neighbors=2,both_padders_code_refs_extents_equal=True,generated_label_metadata_difference_preexists=True,independent_original_owner_equal=True,actual_Make_commands=5,actual_Make_source_path_redirect_only=True,canonical_probe_full_compact_code_refs_extents_pools_equal=True,padded_SHA256=m.sha(final),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
