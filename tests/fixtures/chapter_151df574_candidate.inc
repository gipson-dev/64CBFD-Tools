u16 func_10010F30(s32, u16, u8, s16, u8);
extern s8 D_8008FF00, D_8008FF2C, D_8008FF24, D_8008FF28, D_8008FDB0, D_800BE91B;
extern s8 D_800AB804[];
extern u8 D_8008FF04, D_8008FF08[], D_8008FF30, D_800BE3DE, D_800AB810[];
extern u8 **D_800E0B88;
s32 func_1509CF28(s32, u32 *);
s32 func_1509D08C(s32, s32, s32 *, s32 *);
void func_1509D054(void);
void func_151E30C4(void);

/* Chapter selector. Keep the visible cursor separate from the saved scene index. */
void func_151DF574(void) {
    s32 unused, repeat, row, scan, mask, count, base, available, alpha, y, height;
    s32 color, brightness, opacity, sound = 0;
    s8 previous;
    s8 pass;
    s32 pad[2];
    s32 fade = D_800E0A94;
    s8 scenes[24];

    do {
        previous = D_8008FF00;
        repeat = 0;
        if (D_800E0A96 == 1) {
            if (--D_8008FF00 < 0) D_8008FF00 = 8;
            D_8008FF2C = -1;
        } else if (D_800E0A96 == 2) {
            if (++D_8008FF00 >= 9) D_8008FF00 = 0;
            D_8008FF2C = 1;
        }
        do {
            base = 1;
            mask = count = 0;
            for (row = 0; row < D_8008FF00; row++) base += D_800AB804[row];
            if (D_800E9D00 & 0x8000) mask = -1;
            if (D_8008FF00 == 8 && (D_800E9D00 & 2)) mask |= 1;
            if (D_8008FF00 == 7 && (D_800E9D00 & 4)) mask |= 1;
            if (D_8008FF00 == 6 && (D_800E9D00 & 0x1000)) mask |= 1;
            if (D_8008FF00 == 5 && (D_800E9D00 & 0x4000)) mask |= 1;
            if (D_8008FF00 == 4 && (D_800E9D00 & 0x1000000)) mask |= 1;
            if (D_8008FF00 == 3 && (D_800E9D00 & 0x2000000)) mask |= 1;
            if (D_8008FF00 == 2 && (D_800E9D00 & 0x4000000)) mask |= 1;
            available = func_1509CF28(D_8008FF00, (u32 *)&row);
            if (!D_8008FF00) mask |= 1;
            if (available) {
                for (row = 0; row < D_800AB804[D_8008FF00] - 1; row++) {
                    if (func_1509D08C(D_8008FF00, row, &scan, 0)) mask |= 1 << row;
                    if ((1 << row) & mask) count++;
                }
                func_1509D054();
                if (D_8008FF00 == 8 && D_800BE3DE && !(mask & 8)) {
                    mask |= 8;
                    count++;
                }
            } else {
                mask |= 1 << row;
                count = 1;
            }
            if (!count) {
                D_8008FF00 += D_8008FF2C;
                if (D_8008FF00 >= 9) D_8008FF00 = 0;
                if (D_8008FF00 < 0) D_8008FF00 = 8;
            }
        } while (!count);

        /* Probe the destination first, then draw the old chapter during fade-out. */
        if (D_800E0A96 == 1 || D_800E0A96 == 2) {
            if (previous == D_8008FF00) D_800E0A96 = -1;
            else D_800E0A96 += 2;
            D_8008FF00 = previous;
            repeat = 1;
        }
    } while (repeat);

    if (D_800E0A96 > 0) {
        alpha = D_800E0A95 - D_800BE9E4 * 32;
        if (alpha <= 0) {
            alpha = 0;
            available = D_800E0A96;
            D_800E0A96 = -1;
            if (available == 3) {
                if (--D_8008FF00 < 0) D_8008FF00 = 8;
                D_8008FF2C = -1;
            } else {
                if (++D_8008FF00 >= 9) D_8008FF00 = 0;
                D_8008FF2C = 1;
            }
        }
    } else {
        alpha = D_800E0A95 + D_800BE9E4 * 32;
        if (alpha > 255) alpha = 255;
    }
    D_800E0A95 = alpha;
    alpha = (alpha * fade) >> 8;
    if (alpha >= 254) alpha = 255;
    if (D_8008FF24 > 0) D_8008FF24 -= 2;
    else if (D_8008FF24 < 0) D_8008FF24 += 2;
    if (!D_8008FF24 && D_800E0A95 == 255) {
        if (D_800BE91B <= -50) {
            D_8008FF28 = D_8008FDB0;
            D_8008FDB0++;
            D_8008FF24 = -10;
            sound = 0x4FF;
        } else if (D_800BE91B >= 50) {
            D_8008FF28 = D_8008FDB0;
            D_8008FDB0--;
            D_8008FF24 = 10;
            sound = 0x4FF;
        }
    }
    if (D_8008FDB0 < 0) {
        D_8008FDB0 = 0;
        D_8008FF24 = 0;
        sound = 0;
    }
    if (D_8008FDB0 >= count) {
        D_8008FDB0 = count - 1;
        D_8008FF24 = 0;
        sound = 0;
    }
    func_1504332C(255, 255, 255, alpha);
    func_15042D94(148, 77, 129, D_800AB810, D_8008FF00 + 66);
    scan = 0;
    for (row = 0; row < count; row++) {
        while (!((1 << scan) & mask)) scan++;
        scenes[row] = scan++;
    }
    color = D_8008FF00 * 3;
    func_1504332C(255, 0, 0, alpha);
    pass = -1;
    if (count < 6) {
        y = 47;
        height = count * 11;
    } else {
        y = -(D_8008FDB0 * 11) - D_8008FF24 + 69;
        height = 55;
        if (y > 47) y = 47;
    }
    row = count - 3;
    for (scan = -3; scan < count + 3; scan++) {
        brightness = D_8008FF24 * 12;
        if (brightness < 0) brightness = -brightness;
        if (row == D_8008FDB0) {
            brightness = 255 - brightness;
            if (brightness == 255) {
                brightness = (D_8008FF30 * 2) & 127;
                if (brightness >= 64) brightness = 127 - brightness;
                brightness += 192;
                D_8008FF30 += D_800BE9E4;
            } else D_8008FF30 = 31;
        } else if (D_8008FF28 == row) brightness += 128;
        else brightness = 128;
        if (row == D_8008FDB0) D_8008FF04 = scenes[row];
        if (y < 80) opacity = (y - 70) * 25;
        else if (y > height + 70 && y < height + 80) opacity = (height - y + 80) * 25;
        else opacity = 255;
        if (opacity < 0) opacity = 0;
        if (opacity >= 250) opacity = 255;
        if (alpha < opacity) opacity = alpha;
        func_1504332C((D_8008FF08[color] * brightness) >> 8,
                      (D_8008FF08[color + 1] * brightness) >> 8,
                      (D_8008FF08[color + 2] * brightness) >> 8, opacity);
        if (y >= 70 && y < height + 80 && pass == 0)
            func_15042D94(148, y + 15, 129, D_800E0B88[scenes[row] + base]);
        y += 11;
        if (++row >= count) {
            pass++;
            row = 0;
        }
    }
    if (D_800E0A95 == 255) {
        if (((TitleInputView *)D_8008FDD4)->actions[0] & 4) {
            D_800E0A96 = 1;
            sound = 0x4FF;
        } else if (((TitleInputView *)D_8008FDD4)->actions[0] & 8) {
            D_800E0A96 = 2;
            sound = 0x4FF;
        }
        if ((((TitleInputView *)D_8008FDD4)->actions[0] & 16) && D_8008FF04 != 255) {
            D_800E0B94 = 7;
            D_800E0A88 = (s32)func_151E30C4;
            D_8008FD74 = 3;
            sound = 0x500;
        }
    }
    if (sound) func_10010F30(sound, 18000, 64, 0, 0);
}
