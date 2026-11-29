"""Pin complete original caller/helper and reuse the qualified return-use decoder."""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
from collections import deque
import ast,hashlib,json,re,struct
R=target_packet.ROOT;O=target_packet.OUT;ENTRY=0x15062e24;rom=(R/'conker/conker.us.bin').read_bytes();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
target_packet.prepare()
decoder=target_packet.TOOLROOT/'tests/game_angle_pair_15038468_caller_audit.py';tree=ast.parse(decoder.read_bytes());ns={'deque':deque}
nodes=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name in('access','classify')];assert len(nodes)==2
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(decoder),'exec'),ns)

def main():
    target_packet.prepare()
    asm=(R/'conker/asm/nonmatchings/game_83300/func_15061B4C.s').read_text();helper=(R/'conker/asm/C1D70.s').read_text();start=helper.index('glabel func_15094AB8\n');end=helper.index('endlabel func_15094AB8',start)+len('endlabel func_15094AB8');helper=helper[start:end]+'\n'
    programs={};records=[]
    for name,text in [('func_15061B4C',asm),('func_15094AB8',helper)]:
        rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]+) \*/',text);code={int(pc,16):int(w,16)for off,pc,w in rows}
        for off,pc,w in rows:assert struct.unpack_from('>I',rom,int(off,16))[0]==int(w,16)
        assert (O/(name+'-original.s')).read_text()==text
        assert (O/(name+'-original.bin')).read_bytes()==b''.join(struct.pack('>I',w)for w in code.values())
        programs[name]=code
        records.append(dict(function=name,words=len(code),entry=hex(next(iter(code))),last=hex(max(code))))
    sites=[m.start()for m in re.finditer(re.escape(struct.pack('>I',0x0d418b89)),rom)if m.start()%4==0];assert sites==[0x8f254,0x8f284],sites
    calls=[];parent=programs['func_15061B4C']
    for off in sites:
        pc=off+0x14fd2b50;assert parent[pc]==0x0d418b89
        channels={ch:ns['classify'](parent,pc+8,ch)for ch in('V0','F0')}
        assert all(not q['first_reads']and not q['unresolved_targets']for q in channels.values()),channels
        calls.append(dict(ROM=hex(off),VA=hex(pc),return_channels=channels))
    q=dict(aligned_ROM_JAL_sites=sites,complete_original_bodies=records,calls=calls,existing_decoder_sha256=sha(decoder),known_caller_reads_V0_or_F0=False,V0_forwarded_to_parent_return_unresolved=True,current_void_contract_fully_qualified=False,historical_C_spelling_or_no_computed_route_claimed=False,leaf_argument_words=7,helper_argument_words=6,source_installed=target_packet.installed(),matching_credit=0)
    (O/'caller-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)

if __name__=='__main__':main()
