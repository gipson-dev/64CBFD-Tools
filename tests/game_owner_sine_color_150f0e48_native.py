"""Typed native32 calls, complete record canaries and effective semantic controls."""
import json, struct
from tools.experiments import game_owner_sine_color_150f0e48_match as p
from tools.tests import game_owner_sine_color_150f0e48_reference as ref
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command

BASE = '#include <ultra64.h>\ntypedef struct { f32 x,y,z; } EffectRayVector;\n' + p.DECLS + '\ns32 func_150F0E48(SineEffect150F0E48*,void*) __attribute__((noinline,noclone));\n'
HARNESS = r'''
struct Case {u32 seed,mode,time,afterTime,result,sourceAfter;u8 before[188],after[188],sourceBefore[60],sourceAfterBytes[60];u32 arguments[6],returns[6];};
static const struct Case cases[]={CASES};
static struct {u32 pre[4];SineEffect150F0E48 effect;u32 post[4];} input;
static struct {u32 pre[4];SineEffectSource150F0E48 source;u32 post[4];} owner;
static u8 expected[188];static u32 scratch[8];static const struct Case *current;static u32 calls;
f32 D_800BE9A4,D_800A1870,D_800A1874;
static void quit(u32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static f32 real(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 bits32(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static void bytes32(u8*p,u32 v){u32 i;for(i=0;i<4;i++)p[i]=(u8)(v>>(i*8));}
static f32 service(f32 argument,u32 sine){u32 i=calls++;
 if(i>=6||sine!=(i>=3)||bits32(argument)!=current->arguments[i])quit(2);
 if(current->mode==1&&i==0){input.effect.state.phase[1]=17.25f+(f32)current->seed;input.effect.state.phase[2]=-91.5f-(f32)current->seed;input.effect.state.identity^=0x33;}
 if(current->mode==2&&i==3){input.effect.state.phase[1]=.5f;input.effect.state.phase[2]=.75f;D_800BE9A4=-2.;}
 if(current->mode==3&&i==1){input.effect.state.source=(SineEffectSource150F0E48*)((u8*)&owner.source+4);owner.source.position.x=1234.5f;}
 return real(current->returns[i]);
}
__attribute__((noinline)) f32 func_15144B68(f32 f){return service(f,0);}
__attribute__((noinline)) f32 sinf(f32 f){return service(f,1);}
static void check(const struct Case*c,u32 indirect){u32 i; s32 answer;s32(*volatile callback)(SineEffect150F0E48*,void*)=func_150F0E48;
 current=c;calls=0;
 for(i=0;i<sizeof(input);i++)((u8*)&input)[i]=0xa5;
 for(i=0;i<sizeof(owner);i++)((u8*)&owner)[i]=0x5a;
 for(i=0;i<188;i++){((u8*)&input.effect)[i]=c->before[i];expected[i]=c->after[i];}
 for(i=0;i<60;i++)((u8*)&owner.source)[i]=c->sourceBefore[i];
 for(i=0;i<8;i++)scratch[i]=0xbeef0000u+i;
 input.effect.state.source=&owner.source;bytes32(expected+168,(u32)((u8*)&owner.source+c->sourceAfter));
 D_800BE9A4=real(c->time);D_800A1870=real(CONSTANT0);D_800A1874=real(CONSTANT1);
 answer=indirect?callback(&input.effect,scratch):func_150F0E48(&input.effect,scratch);
 if((u32)answer!=c->result||calls!=(c->result?6u:0u)||bits32(D_800BE9A4)!=c->afterTime)quit(3);
 for(i=0;i<188;i++)if(((u8*)&input.effect)[i]!=expected[i])quit(4);
 for(i=0;i<60;i++)if(((u8*)&owner.source)[i]!=c->sourceAfterBytes[i])quit(5);
 for(i=0;i<4;i++)if(input.pre[i]!=0xa5a5a5a5u||input.post[i]!=0xa5a5a5a5u||owner.pre[i]!=0x5a5a5a5au||owner.post[i]!=0x5a5a5a5au)quit(6);
 for(i=0;i<8;i++)if(scratch[i]!=0xbeef0000u+i)quit(7);
 if(bits32(D_800A1870)!=CONSTANT0||bits32(D_800A1874)!=CONSTANT1)quit(8);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,j,count=0;
 if(sizeof(void*)!=4||sizeof(SineEffect150F0E48)!=188||sizeof(SineEffectSource150F0E48)!=60||sizeof(SineEffectState150F0E48)!=20||(u32)&((SineEffect150F0E48*)0)->state!=168||(u32)&((SineEffect150F0E48*)0)->position!=64||(u32)&((SineEffectState150F0E48*)0)->phase!=8)quit(9);
 for(j=0;j<2;j++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],j);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''

def literal(values):
    return '{' + ','.join('0x%Xu' % ref.U(v) for v in values) + '}'

def backing(m, base, length, fields):
    raw = bytearray(m[base+i] for i in range(length))
    for offset in fields:
        raw[offset:offset+4] = struct.pack('<I', ref.read(m, base+offset))
    return raw

def program():
    rows = []
    corpus = list(ref.cases())
    for c in corpus:
        initial = ref.fixture(c)
        after, calls, value = ref.reference(initial, c)
        before_bytes = backing(initial, ref.EFFECT, 188, (0x38, 0x3C, 0x40, 0x44, 0x48, 0xA8, 0xB0, 0xB4, 0xB8))
        after_bytes = backing(after, ref.EFFECT, 188, (0x38, 0x3C, 0x40, 0x44, 0x48, 0xA8, 0xB0, 0xB4, 0xB8))
        before_source = backing(initial, ref.SOURCE, 60, (0x14, 0x18, 0x1C))
        after_source = backing(after, ref.SOURCE, 60, (0x14, 0x18, 0x1C))
        args = [a[0] for _, a in calls] + [0]*(6-len(calls))
        returns = [ref.returned(c, i+1) for i in range(6)]
        source_after = ref.read(after, ref.EFFECT+0xA8)-ref.SOURCE
        assert source_after in (0, 4)
        row = [str(c.seed), str(c.mutation), hex(ref.read(initial, ref.TIME))+'u', hex(ref.read(after, ref.TIME))+'u', str(value), str(source_after), literal(before_bytes), literal(after_bytes), literal(before_source), literal(after_source), literal(args), literal(returns)]
        rows.append('{' + ','.join(row) + '}')
    a, b = ref.constants()
    return HARNESS.replace('CASES', ',\n'.join(rows)).replace('CONSTANT0', hex(a)+'u').replace('CONSTANT1', hex(b)+'u'), 2*len(corpus)

def main():
    source = (p.O / 'selected-source.c').read_text()
    a, b = function_span(source, p.FN)
    body = source[a:b]
    driver, expected = program()
    controls = {
        'identity-gate': body.replace('source->identity != effect->state.identity', 'source->identity == effect->state.identity'),
        'position-z': body.replace('effect->position.z = source->position.z', 'effect->position.z = source->position.y'),
        'third-phase-rate': body.replace('0.25f * D_800BE9A4', '0.5f * D_800BE9A4'),
        'second-phase-source': body.replace('D_800A1874 * D_800BE9A4', 'D_800A1870 * D_800BE9A4'),
        'first-sine-phase': body.replace('sinf(state->phase[0])', 'sinf(state->phase[1])'),
        'alpha-bias': body.replace('50.0f + 200.0f', '50.0f + 201.0f'),
    }
    assert all(v != body for v in controls.values())
    rows = []
    for label, content, opt, valid in [(f'positive-{v[1:]}', body, v, True) for v in ('-O0', '-O2', '-O3')] + [('positive-lto', body, '-O2', True)] + [(n, content, '-O2', False) for n, content in controls.items()]:
        target, main, exe = [p.O / ('native-' + label + suffix) for suffix in ('-target.c', '-driver.c', '.elf')]
        assert not exe.exists()
        target.write_text(BASE + content)
        main.write_text(BASE + driver)
        cmd = native_command(opt) + (['-flto'] if label == 'positive-lto' else [])
        q = p.subprocess.run(cmd + [str(target.relative_to(p.R)), str(main.relative_to(p.R)), '-o', str(exe.relative_to(p.R))], cwd=p.R, capture_output=True, text=True)
        (p.O / ('native-' + label + '.log')).write_text(q.stdout+q.stderr)
        assert q.returncode == 0 and not q.stderr, (label, q.stderr[-2500:])
        q = p.subprocess.run([str(exe)], capture_output=True)
        if valid:
            assert q.returncode == 0 and len(q.stdout) == 4 and struct.unpack('<I', q.stdout)[0] == expected, (label, q.returncode, q.stdout)
        else:
            assert q.returncode in range(1, 10) and not q.stdout, (label, q.returncode, q.stdout)
        rows.append(dict(label=label, exit=q.returncode, executions=expected if valid else 0))
        print(json.dumps(rows[-1]), flush=True)
    report = dict(function=p.FN, separate_target_and_driver_TUs=True, typed_backed_source_effect_payload_and_callback=True, direct_and_volatile_callback_calls=True, full_record_source_and_canaries_checked=True, positive_profiles=4, executions_per_profile=expected, native_executions=4*expected, UBSan_trapping=True, effective_negative_controls=len(controls), service_argument_order_and_mutations_checked=True, native_aliases_and_nonfinite_casts_excluded=True, hardware_and_actual_math_library_acceptance_not_claimed=True, runs=rows, source_installed=False, matching_credit=0)
    (p.O / 'native-qualification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
