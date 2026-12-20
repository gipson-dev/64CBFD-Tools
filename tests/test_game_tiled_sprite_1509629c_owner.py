"""Compile and exercise the private tiled sprite renderer in its original owner."""
import hashlib
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from tools.experiments import tiled_sprite_trace

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "conker/src/game/generated_C1D70.c"
OUT = ROOT / "conker/build/game-tiled-sprite-1509629c-study"
NAME = "func_1509629C"
BOUND_SHA256 = "493758787b4fad00a3cdc833e1fb96d8c89b54fe6dba812e419e262bda0985ac"

CANDIDATE = r"""
Gfx *func_1509629C(Gfx *output, structC1D70Source *texture,
                   f32 scaleX, f32 scaleY,
                   f32 screenX, f32 screenY,
                   s32 sourceWidth, s32 sourceHeight, s32 flags,
                   s32 textureOffsetX, s32 textureOffsetY, s32 frame) {
    s32 width, height, fullWidth, firstHeight, fullHeight;
    s32 x0, y0, dx, dy, col, row, s, t;
    s32 stepX, stepY, columns, rows;
    f32 x, y;
    s32 startS, startT;
    f32 rowHeight, nextY, nextX;
    f32 pixels = 32.0f, unit = 4096, twice = 8192.0f;
    structC1D70Source tile;

    /* Bit 0 excludes a one-texel border on both sides of each tile. */
    width = texture->unk6;
    height = texture->unk8;
    if (flags & 1) {
        width -= 2;
        height -= 2;
    }

    fullWidth = width;
    fullHeight = height;

    /* Bits 1 and 2 reverse the S and T texture steps independently. */
    if (flags & 2) {
        stepX = (s32)(-(unit * 1024.0f) / scaleX) & 0xffff;
        startS = (texture->unk6 + 255) << 5;
    } else {
        stepX = (s32)((unit * 1024.0f) / scaleX);
        startS = 8192;
    }
    if (flags & 4) {
        stepY = (s32)(-(unit * 1024.0f) / scaleY) & 0xffff;
        startT = (texture->unk8 + 255) << 5;
    } else {
        stepY = (unit * 1024.0f) / scaleY;
        startT = 8192;
    }

    columns = (sourceWidth + width - 1) / width;
    rows = (sourceHeight + height - 1) / height;
    screenX -= sourceWidth * scaleX / twice;
    screenY -= sourceHeight * scaleY / twice;
    tile.unk0 = texture->unk0 + frame * columns * rows;
    tile.unk4 = 1;
    tile.unk6 = texture->unk6;
    tile.unkA = texture->unkA;
    tile.unkB = texture->unkB;

    /* Every column starts with the remainder row. Only the last column narrows. */
    firstHeight = sourceHeight - (rows - 1) * height;

    x = screenX;
    for (col = 0; col < columns;) {
        rowHeight = firstHeight * scaleY / 4096.0f;
        tile.unk8 = firstHeight;
        y = screenY;
        if (++col == columns) {
            width = sourceWidth - (columns - 1) * width;
            tile.unk6 = width;
            if (flags & 1) tile.unk6 += 2;
        }
        nextX = x + width * scaleX / unit;
        s = startS;
        if (flags & 1) s += (s32)(32.0f - (x - (s32)x) * pixels * (4096.0f / scaleX));
        s += textureOffsetX;
        if (flags & 1) tile.unk8 += 2;
        for (row = 0; row < rows; row++) {
            nextY = y + rowHeight;
            t = startT;
            if (flags & 1) t += (s32)(32.0f - (y - (s32)y) * pixels * (4096.0f / scaleY));
            x0 = x;
            y0 = y;
            dx = (s32)nextX - (s32)x;
            dy = (s32)nextY - (s32)y;
            output = (Gfx *)func_15094F70((s32)output, &tile, 0, NULL, 0, 0, 0, 2, 3);
            tile.unk0++;
            gSPScisTextureRectangle(output++, x0 * 4, y0 * 4,
                (x0 + dx + textureOffsetY) * 4, (y0 + dy) * 4, 0, s, t, stepX, stepY);
            if (!row) {
                tile.unk8 = texture->unk8;
                rowHeight = fullHeight * scaleY / unit;
            }
            y = nextY;
        }
        x = nextX;
    }
    return output;
}
""".strip()


# Preserve the exact-length draft while exploring the missing outer-loop move.
DIVISION = (CANDIDATE.replace("(unit * 1024.0f)", "4194304.0f")
            .replace("firstHeight * scaleY / 4096.0f", "firstHeight * scaleY / unit")
            .replace("(columns - 1) * width", "(col - 1) * fullWidth")
            .replace("tile.unk8 += 2;", "tile.unk8 = firstHeight + 2;"))
DIVISION_SHA256 = "c67fcee8068b1a12b50c929db9988f7a050dbd2b43f930d136f47de911b97267"

NATIVE = r"""
static Gfx dl[128];
static u32 buf[4096*200], n;
static structC1D70Source image={300,4,0,32,16,2,1};
static int bad;
s32 func_15094F70(s32 cursor,structC1D70Source *d,s32 a,u8*b,s32 c,s32 e,s32 f,s32 g,s32 h){
    if(a||b||c||e||f||g!=2||h!=3)bad=1;
    buf[n++]=d->unk0;buf[n++]=d->unk4;buf[n++]=d->unk6;buf[n++]=d->unk8;
    buf[n++]=d->unkA;buf[n++]=d->unkB;n+=6;
    return cursor+8;
}
void _start(void){
    float sx[]={1024,4096,6000,8192},sy[]={2048,4096,5120,7100};
    float x[]={-17.25f,0,32.5f,128.125f},y[]={-50.5f,-1.25f,63.25f,140.25f};
    int w[]={13,30,32,65},h[]={16,17,45,63};
    for(int i=0;i<4096;i++){
        int j=n++;
        Gfx *end=func_1509629C(dl,&image,sx[i/8%4],sy[i/32%4],x[i/128%4],y[i/512%4],
                w[i/13%4],h[i/23%4],i%8,i%13-5,i%7-2,i%4);
        int count=(end-dl)/4;
        if(n!=j+1+12*count)bad=1;
        buf[j++]=count;
        for(int t=0;t<count;t++){
            j+=6;
            for(int k=1;k<=3;k++){
                buf[j++]=dl[t*4+k].words.w0;
                buf[j++]=dl[t*4+k].words.w1;
            }
        }
    }
    int wrote;
    asm volatile("int $0x80":"=a"(wrote):"a"(4),"b"(1),"c"(buf),"d"(n*4):"memory");
    asm volatile("int $0x80"::"a"(1),"b"(bad||wrote!=n*4));
    __builtin_unreachable();
}
"""


STUB = CANDIDATE.split(" {", 1)[0] + " {\n    return 0;\n}"


def proposed(source, candidate=CANDIDATE):
    start = source.index("Gfx *" + NAME + "(")
    end = source.index("\n}", start) + 2
    if source[start:end] not in (STUB, DIVISION):
        raise ValueError("Unexpected sprite renderer or signature")
    return source[:start] + candidate + source[end:]


class SpriteOwner(unittest.TestCase):
    candidate = CANDIDATE
    digest = BOUND_SHA256
    length = 422
    direct = 189
    filename = "bound.bin"

    def test_owner(self):
        from tools.experiments.game_actor_state_tick_integration import same_functions
        from tools.experiments.game_player_status_accessor_match import alloc_pools
        from tools.experiments.game_remaining_donor_candidates import compile_owner
        from tools.pad_generated_object import parse_object

        original = SOURCE.read_bytes()
        source = SOURCE.read_text()
        OUT.mkdir(parents=True, exist_ok=True)
        control, _ = compile_owner(ROOT, OUT, proposed(source, STUB), "control")
        obj, _ = compile_owner(ROOT, OUT, proposed(source, self.candidate), self.filename[:-4])
        self.assertEqual(same_functions(control, obj, (NAME,)), 18)
        old, new = alloc_pools(control), alloc_pools(obj)
        # Only the general and floating-point register masks may grow.
        prior = old.pop(".reginfo")
        updated = new.pop(".reginfo")
        self.assertEqual(old, new)
        self.assertEqual(prior[:4] + prior[5:], updated[:4] + updated[5:])
        self.assertEqual(struct.unpack(">6I", prior[4]),
                         (0xA33FFFFE, 0, 0x00FFFFFF, 0, 0, 0x7FF0))
        self.assertEqual(struct.unpack(">6I", updated[4]),
                         (0xE3FFFFFE, 0, 0xFFFFFFFF, 0, 0, 0x7FF0))

        text, functions, refs = parse_object(obj)
        start = functions[NAME]["value"]
        self.assertEqual(functions[NAME]["size"], self.length * 4)
        body = bytearray(text[start:start + self.length * 4])
        self.assertEqual({p - start: r for p, r in refs.items() if start <= p < start + len(body)},
                         {1080: [("R_MIPS_26", "func_15094F70")]})
        self.assertEqual(struct.unpack_from(">I", body, 1080)[0], 0x0C000000)
        struct.pack_into(">I", body, 1080, 0x0C000000 | ((tiled_sprite_trace.LOAD_TILE >> 2) & 0x3FFFFFF))
        self.assertEqual(hashlib.sha256(body).hexdigest(), self.digest)
        rom = (ROOT / "conker/conker.us.bin").read_bytes()
        retail = struct.unpack_from(">422I", rom, 0xC374C)
        words = struct.unpack(f">{self.length}I", body)
        self.assertEqual(words[0], 0x27BD0000 | ((-344) & 0xFFFF))
        self.assertEqual(words[270], retail[270])
        self.assertEqual(sum(x == y for x, y in zip(words, retail)), self.direct)
        # The two clipping paths and the command stores share the retail
        # instruction sequence. The S increment is still allocated to t3.
        self.assertEqual(words[281:325], retail[281:325])
        self.assertEqual(words[326:392], retail[326:392])
        self.assertEqual(words[325], 0x000B1400)  # sll v0,t3,16
        self.assertEqual(retail[325], 0x000D1400)  # sll v0,t5,16
        self.check_loop(words, retail)
        self.assertEqual(SOURCE.read_bytes(), original)
        (OUT / self.filename).write_bytes(body)

    def check_loop(self, words, retail):
        self.assertEqual(words[402:], retail[402:])

    def test_native(self):
        source = SOURCE.read_text()
        end = source.index("} structC1D70Source;") + len("} structC1D70Source;")
        begin = source.rindex("typedef struct {", 0, end)
        prefix = "#include <ultra64.h>\n" + source[begin:end] + "\n"
        prefix += "s32 func_15094F70(s32, structC1D70Source *, s32, u8 *, s32, s32, s32, s32, s32);\n"
        include = ROOT / "conker/include"
        cmd = ["gcc", "-nostdinc", "-fwrapv", "-D_LANGUAGE_C", "-D_FINALROM",
               "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32", "-m32", "-ffreestanding",
               "-nostdlib", "-fno-pie", "-no-pie", "-fno-strict-aliasing",
               "-mstackrealign", "-msse2", "-mfpmath=sse"]
        cmd.extend("-I" + str(include / sub) for sub in ("", "2.0L", "2.0L/PR", "libc"))

        def digest(body, opt):
            with tempfile.TemporaryDirectory() as work:
                (Path(work) / "sprite.c").write_text(prefix + body + NATIVE)
                subprocess.run(cmd + [opt, "sprite.c", "-o", "sprite"], cwd=work, check=True)
                trace = subprocess.check_output(["./sprite"], cwd=work)
                self.assertEqual(len(trace), 933712)
                return hashlib.sha256(trace).hexdigest()

        for opt in ("-O0", "-O2"):
            self.assertEqual(digest(self.candidate, opt), tiled_sprite_trace.REFERENCE)
        for old, new in (("tile.unk8 = firstHeight;", "tile.unk8 = fullHeight;"),
                         ("tile.unk0++;", "tile.unk0 += 2;"),
                         ("if (flags & 4)", "if (flags & 2)"),
                         ("s += textureOffsetX;", "s -= textureOffsetX;")):
            self.assertEqual(self.candidate.count(old), 1)
            self.assertNotEqual(digest(self.candidate.replace(old, new), "-O2"),
                                tiled_sprite_trace.REFERENCE)

    def test_z_trace(self):
        try:
            import unicorn
        except ImportError:
            self.skipTest("Run with Unicorn after the IDO owner build")
        body = (OUT / self.filename).read_bytes()
        self.assertEqual(hashlib.sha256(body).hexdigest(), self.digest)
        rom = (ROOT / "conker/conker.us.bin").read_bytes()
        tiled_sprite_trace.check(rom[0xC374C:0xC3DE4], body)


class DivisionOwner(SpriteOwner):
    candidate = DIVISION
    digest = DIVISION_SHA256
    length = 421
    direct = 202
    filename = "division.bin"

    def check_loop(self, words, retail):
        # Single-precision divisions for the four step choices, two screen
        # offsets, two row sizes, column size and subpixel adjustments.
        def divides(code):
            return [i for i, w in enumerate(code) if w & 0xFFE0003F == 0x46000003]

        self.assertEqual(divides(words), [39, 50, 61, 72, 103, 119, 158, 185, 191, 239, 392])
        self.assertEqual(len(divides(retail)), len(divides(words)))
        # The updated index equals the column count on the final column.
        # IDO spills a1 at the same two sites as retail, but the live values
        # differ: firstHeight in this draft and the incremented index in retail.
        for i in (227, 398):
            self.assertEqual(words[i], retail[i])
        self.assertEqual(words[167], 0x2479FFFF)  # addiu t9,v1,-1
        self.assertEqual(words[394] & 0xFC00FFFF, retail[394] & 0xFC00FFFF)
        self.assertEqual(words[401:], retail[402:])
