extern s8 D_800E0BB0, D_800E0BE6;
extern u16 D_800D18A0;
extern s32 D_80082FA0;
extern s8 *D_800872A0;
s32 func_150859AC(s16, s16);

#define ROUND_POINTS(i) (*(s16 *)(D_8008FDD4 + 0x46 + (i) * 2))
#define ROUND_TEAM(i) (*(u8 *)((u8 *)&D_800CC2D0[i] + 0x128))
#define ROUND_TIE(i) (D_800CC2D0[i].unk31C->unk1AA)

/* Refresh individual or team placements and latch the end-of-round result. */
s32 func_151E565C(void) {
    s32 i, j, team;
    s16 slot;
    s32 stat;
    s32 active, eligible;
    s32 bonus;
    s32 finished = 0;
    s32 scores[16];
    s32 limit, metric;
    s16 points, rival, threshold;
    u8 mask;

    if (D_800E0C20) return 1;
    if (D_800E0BE0[3] >= 3 && D_8008FD78 <= 0) {
        D_800E0AAA = -1;
        finished = 1;
    }

    if (D_8008FDC8) {
        limit = D_8008FD8C;
        threshold = -1;
        for (i = 0; i < D_8008FD8C; i++) {
            if (D_800E0BE6 && ROUND_POINTS(i) >= D_800E0BE6) {
                threshold = D_800E0BE6;
                finished = 1;
            }
            if ((D_800D18A0 & (1 << i)) && D_800E0AB0[i] == -1) {
                D_800E0AB0[i] = D_800E0AA9--;
            }
        }
        eligible = *(s8 *)&D_800BE618 - D_8008FD70;
        D_800E0AAA = -1;
        if (eligible < 2 || D_8008FD94 - D_8008FD70 <= 0) finished = 1;
        if (D_8008FDC0 & 0x80) {
            for (i = 0; i < D_8008FD90; i++) {
                if (D_800E0AB0[i] != -1) {
                    D_800E0AC0[i] = D_800E0AB0[i];
                } else if (D_800872A0[i * 0x84 + 0x2A] == 127) {
                    D_800E0AC0[i] = D_800872A0[i * 0x84 + 0x29];
                } else {
                    D_800E0AC0[i] = D_800872A0[i * 0x84 + 0x2A];
                }
            }
        } else {
            for (i = 0; i < D_8008FD90; i++) {
                if (D_80087270[i] == 10) continue;
                if (D_800E0AB0[i] != -1) {
                    D_800E0AC0[i] = D_800E0AB0[i];
                    continue;
                }
                D_800E0AC0[i] = 1;
                points = ROUND_POINTS(i);
                if (points >= threshold) points += 1000;
                points -= ((s16 *)D_800E0AD0)[i];
                for (j = 0; j < limit; j++) {
                    if (j == i || D_800E0AB0[j] != -1 || D_80087270[j] == 10) continue;
                    rival = ROUND_POINTS(j);
                    if (rival >= threshold) rival += 1000;
                    rival -= ((s16 *)D_800E0AD0)[j];
                    if (rival > points) D_800E0AC0[i]++;
                    else if (rival == points) {
                        if (ROUND_TIE(j) < ROUND_TIE(i)) D_800E0AC0[i]++;
                        else if (ROUND_TIE(i) == ROUND_TIE(j) && j < i && j > D_80082FA0)
                            D_800E0AC0[i]++;
                    }
                }
            }
        }
        D_800E0C20 = finished;
        return finished;
    }

    for (i = 0; i < 16; i++) scores[i] = 0;
    for (i = 0; i < D_8008FD8C; i++) {
        team = ROUND_TEAM(i);
        scores[team] += ROUND_POINTS(i);
        slot = i;
        bonus = func_150859AC(slot, 4);
        stat = func_150859AC(slot, 3);
        scores[team + 4] += (stat * 4 - stat) * 2 + bonus;
        scores[team + 8] = func_150859AC(team, 6);
        scores[team + 12] += ROUND_TIE(i);
    }
    metric = 8;
    limit = -1;
    switch (((u8 *)D_8008FDD4)[0x42]) {
    case 0:
        limit = D_800E0BE0[4];
        break;
    case 2:
    case 8:
    case 10:
        limit = D_800E0BE0[0x12];
        break;
    case 9:
        metric = D_800E0BE0[3] >= 3 ? 0 : 4;
        break;
    }
    if (limit > 0) {
        for (i = 0; i < D_800E0BB0; i++) {
            if (scores[i + metric] >= limit) {
                finished = 1;
                D_800E0AAA = i;
            }
        }
    }
    func_150432FC(20, 20);
    for (i = 0; i < D_800E0BB0; i++) {
        if (D_800E0AB0[i] != -1) {
            D_800E0AC0[i] = D_800E0AB0[i];
            continue;
        }
        D_800E0AC0[i] = 1;
        for (j = 0; j < D_800E0BB0; j++) {
            if (j == i || D_800E0AB0[j] != -1) continue;
            if (scores[i + metric] < scores[j + metric]) D_800E0AC0[i]++;
            else if (scores[i + metric] == scores[j + metric]) {
                if (scores[i] < scores[j]) D_800E0AC0[i]++;
                else if (scores[i] == scores[j] && scores[j + 12] < scores[i + 12])
                    D_800E0AC0[i]++;
            }
        }
    }
    mask = 0;
    active = 0;
    for (i = 0; i < D_8008FD8C; i++) {
        if (D_80087270[i] == 10) continue;
        team = ROUND_TEAM(i);
        if (!(D_800D18A0 & (1 << i))) mask |= 1 << team;
    }
    eligible = 0;
    for (i = 0; i < 4; i++) {
        if (mask & (1 << i)) {
            active++;
            if (D_800E0AA8 & (1 << i)) eligible++;
        } else if (D_800E0AB0[i] == -1) {
            D_800E0AB0[i] = D_800E0AA9--;
        }
    }
    if (!eligible || active < 2) {
        finished = 1;
        D_800E0AAA = -1;
    }
    D_800E0C20 = finished;
    return finished;
}
#undef ROUND_POINTS
#undef ROUND_TEAM
#undef ROUND_TIE
