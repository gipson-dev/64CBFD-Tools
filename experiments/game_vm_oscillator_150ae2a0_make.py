from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Execute the complete proposed owner recipe with explicit private ASM redirects."""
import json,shlex,subprocess,hashlib
from tools.experiments import game_vm_oscillator_150ae2a0_compile as m
O=m.O;C=m.C

def main():
    target_packet.prepare()
    recipe=m.commands('replay-actual',True);executed=[];lines=[]
    for args in recipe:
        args=[(O/'final-probe.c').relative_to(C).as_posix()if x==m.SOURCE else(O/'proposed-original-owner.s').relative_to(C).as_posix()if x=='asm/DAFA0.s'else x for x in args]
        executed.append(args);lines.append(' '.join('>'if x=='>'else shlex.quote(x)for x in args))
    mk=O/'replay-actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+line+'\n'for line in lines))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'replay-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
    obj=O/'replay-actual-make/src/game/generated_DAFA0.c.o';assert obj.read_bytes()==(O/'replay-proposed-generated.o').read_bytes()
    compact=obj.with_suffix('.o.compact');raw=O/'qualified-owner.o';a,af,ar=m.parse_object(raw);b,bf,br=m.parse_object(compact)
    assert(a,ar)==(b,br)and{n:(f['value'],f['size'])for n,f in af.items()}=={n:(f['value'],f['size'])for n,f in bf.items()}
    assert m.normalized_pools(raw)==m.normalized_pools(compact)
    canonical=(O/'qualified-source.c').read_text();probe=(O/'final-probe.c').read_text()
    assert canonical.replace('asm/nonmatchings/generated_DAFA0/func_150ADAF0.s','build/game-vm-unwind-and-oscillator-150ae280-private/interpreter.s').replace('asm/nonmatchings/generated_DAFA0/func_150AE280.s','build/game-vm-unwind-and-oscillator-150ae280-private/unwind.s')==probe
    (O/'replay-canonical-probe-owner.o').write_bytes(compact.read_bytes())
    identity=json.dumps(dict(text=a.hex(),relocations=ar,functions={n:(f['value'],f['size'])for n,f in af.items()},pools=m.normalized_pools(compact)),sort_keys=True).encode()
    data=dict(actual_Make_commands=5,source_discovery_override_scoped_to_owner=True,production_ASM_path_redirects_exactly2=True,all5_raw_functions_and_full_compact_text_relocations_and_pools_equal=True,independent_padded_owner_equal=True,compiler_profile='unchanged O2 g3 mips2 o32',executed_recipe=executed,padded_SHA256=m.sha(obj),canonical_probe_raw_SHA256=m.sha(compact),compact_code_relocations_extents_and_pools_SHA256=hashlib.sha256(identity).hexdigest(),full_intermediate_metadata_hash_retained_in_receipt=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-actual-Make.json').write_text(json.dumps(data,indent=2)+'\n')
    owner=json.loads((O/'replay-owner.json').read_bytes());owner.update(actual_Make_pending=False,actual_Make_commands=5,explicit_private_source_ASM_redirects_verified=True);(O/'replay-owner.json').write_text(json.dumps(owner,indent=2)+'\n')
    print(json.dumps({k:v for k,v in data.items()if k not in('executed_recipe','canonical_probe_raw_SHA256')}),flush=True)
if __name__=='__main__':main()
