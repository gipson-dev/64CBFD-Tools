"""Prove actual argument definitions at both original calls, including unused angle."""
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_abi import *
def last_definitions(cfg,node,reg):
    todo=list(cfg.predecessors[node]);seen=set();definitions=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);kind,i,*_=n
        defs=rw(cfg.words[i])[1]if kind in('i','d')else VOLATILE if kind=='c'else set()
        if reg in defs:definitions.add(n)
        else:
            assert n!=cfg.start,('Undefined incoming argument',reg,node)
            todo.extend(cfg.predecessors[n])
    assert definitions;return definitions
def main():
    out=O/'arguments-v5.json';assert not out.exists()and json.loads((O/'abi-v3.json').read_bytes())['passed']
    parent=CFG(struct.unpack('>285I',(O/'interfaces-v2/func_1516CC58.bin').read_bytes()),PARENT);expected={4:0x02002025,5:0x2605005c,6:0x26060060,7:0x26070058};routes=[]
    for i in(67,168):
        definitions={}
        for reg,word in expected.items():
            nodes=last_definitions(parent,('c',i),reg)
            assert all(n[0]in('i','d')and parent.words[n[1]]==word for n in nodes),(i,reg,nodes)
            definitions[str(reg)]=[dict(site=hex(PARENT+4*n[1]),word=hex(parent.words[n[1]]),delay=n[0]=='d')for n in sorted(nodes)]
        saved=last_definitions(parent,('c',i),16);assert all(n[0]in('i','d')and parent.words[n[1]]==0x00808025 for n in saved),saved
        routes.append(dict(site=hex(PARENT+4*i),argument_definitions=definitions,S0_is_parent_incoming_A0=True))
    root=struct.unpack('>133I',(O/'original-target.bin').read_bytes());assert root[33]==0xc4880058
    result=dict(passed=True,API='void(TextClampRecord *record, f32 *x, f32 *y, f32 *unusedAngle)',both_actual_calls=routes,output_offsets_from_record={'x':'0x5C','y':'0x60','unusedAngle':'0x58'},unusedAngle_points_to_actual_f32_angle_field=True,unused_fourth_argument_preserved_in_API=True,actual_root_A3_only_saved_to_home=True,parent_return_lifetime_receipt='abi-v3.json',record_type_is_private_recovery_pending_source_definition=True,source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
