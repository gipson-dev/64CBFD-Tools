"""Give the accepted producer and recovered callback compatible live union-vector storage."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from tools.experiments import game_sampled_burst_emitter_15109848_match as private

POSITION = '''typedef struct {
    f32 x, y, z;
} CompositeEffectPosition;'''
VECTOR = POSITION + '''

/* Transform arrays and typed descriptor copies share these actual vector objects. */
typedef union {
    CompositeEffectPosition composite;
    struct17 vector;
    f32 xyz[3];
} OwnerEffectVector1368C0;
'''

def recover_vectors(body):
    text = (B/SRC).read_text()
    a, b = function_span(text, FN)
    assert body.count(POSITION) == 1
    body = body.replace(POSITION + '\n', '', 1)
    text = text[:a] + body + text[b:]
    marker = 'extern f32 D_800A24B0[][3];'
    assert text.count(marker) == 1
    text = text.replace(marker, VECTOR + '\n' + marker)
    old = 'extern void (*D_80088C64[])(u8 *, f32 *, f32 *, f32 *, f32 *, f32 *);'
    new = 'extern void (*D_80088C64[])(u8 *, OwnerEffectVector1368C0 *, OwnerEffectVector1368C0 *, OwnerEffectVector1368C0 *, OwnerEffectVector1368C0 *, OwnerEffectVector1368C0 *);'
    assert text.count(old) == 1
    text = text.replace(old, new)
    a, b = function_span(text, 'func_151094FC')
    caller = text[a:b]
    for name in ('position', 'start', 'end', 'reference'):
        old = '    f32 ' + name + '[3];'
        assert caller.count(old) == 1
        caller = caller.replace(old, '    OwnerEffectVector1368C0 ' + name + ';')
    caller = caller.replace('union { struct17 vector; f32 xyz[3]; } direction;', 'OwnerEffectVector1368C0 direction;')
    for name in ('position', 'start', 'end', 'reference'):
        caller = caller.replace(', ' + name + ', matrix)', ', ' + name + '.xyz, matrix)')
    for name in ('start', 'end', 'reference'):
        for i in range(3):
            caller = caller.replace(name+'['+str(i)+']', name+'.xyz['+str(i)+']')
    old = 'D_80088C64[state->emitCallback](effect, position, start, end, reference, direction.xyz);'
    new = 'D_80088C64[state->emitCallback](effect, &position, &start, &end, &reference, &direction);'
    assert caller.count(old) == 1
    caller = caller.replace(old, new)
    return text[:a] + caller + text[b:]
