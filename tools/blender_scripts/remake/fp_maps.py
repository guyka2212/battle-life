# md remake: bake the first-person arms' maps from the distance fields (exec'd by chr_fp_arms_v2.py). Same looks and wear rules as the soldier.
fld = bake_fields(objs, [(FPARTS[n][0], FPARTS[n][1]) for n in NM], micro, RES, SS, .62, log)
aoL = contact_ao(objs, objs, min(1024, RES), dist=.05); R = RES * SS; m = fld["mask"]; idx = np.nonzero(m); sl = fld["slot"].astype(np.int32); Pm = fld["P"][idx]; S_ = sl[idx]; cv = fld["cv"][idx]; fao = fld["ao"][idx]; ca = np.clip(upsample(aoL, R // aoL.shape[0])[idx], 0, 1)
n1, n2, n3 = fbm(Pm, 34, 3, 1), fbm(Pm, 140, 2, 5), fbm(Pm, 8, 2, 8); hard = np.isin(S_, (ARM_A, ARM_B, FRAME, TRIM)); edge = sstep(.12, .34, cv + .16 * n1 + .07 * n2) * hard; chips = sstep(.64, .78, n2 * .6 + n1 * .7 + .5 * np.clip(cv, 0, .4)) * np.isin(S_, (ARM_A, ARM_B, TRIM)); AO = np.clip(fao * (.35 + .65 * ca), 0, 1)
dirt = np.clip(.70 * sstep(.75, .25, fao) + .45 * sstep(.8, .35, ca) + .22 * sstep(.1, .6, n3), 0, 1); tone = 1 + .10 * n3 + .06 * n1; ROUGH = {SUIT: .18, WEB: .22, RUBBER: .34, GLOVE: .33}
def tex_of(vals): a = np.zeros((R, R, vals.shape[1]), F); a[idx] = vals; d, mm = down(a, m, SS); return dilate(d, mm)
T_ = {}; nn = tex_of(fld["n"][idx]); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-6); nn[np.linalg.norm(nn, axis=2) < .5] = (0, 0, 1); T_["n"] = save_png(TEXD + "/T_FP_Arms_Normal.png", nn * .5 + .5)
mt = np.array([MET["default"][i] for i in range(10)], F); M_, G_ = mt[S_, 0].copy(), mt[S_, 1].copy()
for k_, v_ in ROUGH.items(): G_[S_ == k_] = v_
bare = np.clip(edge * .85 + chips * .8, 0, 1) * hard * .55; M_ = M_ * (1 - bare) + .95 * bare; G_ = G_ * (1 - bare) + .62 * bare; G_ = np.clip(G_ + .07 * n1 + .04 * n2 - .24 * dirt + .05 * (S_ == GLOVE) * np.clip(cv * 2, -1, 1), .04, .97)
a = tex_of(np.stack([M_, AO, np.isin(S_, (SUIT, WEB, GLOVE, RUBBER)).astype(F), G_], 1)); T_["m"] = save_png(TEXD + "/T_FP_Arms_MaskMap.png", a[..., :3], a[..., 3])
for sid, sk in SK.items():
    pal = np.array([sk["col"][i] for i in range(10)], F); c = pal[S_] * tone[:, None]
    if sk.get("camo"): cc, thr = sk["camo"]; k_ = (noise(Pm * V(16, 11, 16) + 2, 1, 3) + .35 * noise(Pm, 40) > thr) & np.isin(S_, (ARM_A,)); c[k_] = np.array(cc, F)
    wv = .35 + .75 * sk["wear"]; w = np.clip(edge * .7 * wv + chips * wv, 0, 1)[:, None]; hi_ = np.where(hard[:, None], np.array((.40, .40, .40), F), c); c = c * (1 - w) + hi_ * w
    lt = np.isin(S_, (SUIT, WEB, GLOVE))[:, None] * np.clip(cv * 1.1, -.4, .6)[:, None]; c = c * (1 + lt); g = (dirt * (.25 + .7 * sk["grime"]))[:, None]; gc = np.array((.060, .046, .030), F); c = c * (1 - .75 * g) + gc * .75 * g * (c.mean(1, keepdims=True) * 2 + .25); c *= (.62 + .38 * AO)[:, None]
    e_ = np.zeros_like(c); e_[S_ == LIGHT] = sk["light"][0]
    if sk.get("trim_emit"): e_[S_ == TRIM] = np.array(sk["col"][TRIM], F) * sk["trim_emit"]
    T_["b_" + sid] = save_png(TEXD + "/T_FP_Arms_%s_BaseColor.png" % sid, l2s(tex_of(np.clip(c, 0, 1))), data=False); T_["e_" + sid] = save_png(TEXD + "/T_FP_Arms_%s_Emission.png" % sid, l2s(tex_of(e_)), data=False)
tm = np.zeros((len(S_), 3), F); tm[:, 0] = (S_ == ARM_A) * (1 - .8 * np.clip(edge + chips, 0, 1)); tm[:, 1] = S_ == LIGHT; save_png(TEXD + "/T_FP_Arms_TeamMask.png", tex_of(tm))
body_.data.materials.clear(); body_.data.materials.append(pbr("M_" + NAME, T_["b_Recruit"], T_["m"], T_["n"], T_["e_Recruit"], 3.0)); result["cover"] = round(float(m.mean()), 3); result["log"] = log
