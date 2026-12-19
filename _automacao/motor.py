#!/usr/bin/env python3
"""Motor de criativos AAS — gera Reels (1080x1920 MP4) e carrosséis (1080x1350 JPG)
a partir de um roteiro JSON.

Uso:
  python3 motor.py reel roteiro.json saida.mp4
  python3 motor.py carrossel roteiro.json pasta_saida/

Roteiro de Reel: {"cenas": [ ... ]}  — tipos de cena:
  {"t":"texto","eyebrow":"...","linhas":["...","..."],"ouro":[indices],"dur":3.2}
  {"t":"portfolio","eyebrow":"PROJETOS EM DESTAQUE","projetos":["adao-rosa-monteiro",...],"por":1.4}
  {"t":"lista","eyebrow":"...","itens":["...","..."],"dur":4.6,"passo":0.4}  (passo = intervalo entre itens, em s)
  {"t":"numero","eyebrow":"...","grande":"R$ 600","linhas":["...","..."],"dur":3.2}
  {"t":"passos","eyebrow":"...","itens":[["Descoberta","texto curto"],...],"dur":5}
  {"t":"mito","eyebrow":"MITO 1 DE 3","mito":"...","destaque":"R$ 600","verdade":["...","..."]}  (destaque opcional)
  {"t":"texto",...,"sub":"linha menor opcional abaixo"}
  {"t":"versus","eyebrow":"...","lados":[{"rotulo":"...","pre":"a partir de","grande":"R$ 600","itens":["..."],"destaque":false},{...}],"rodape":"...","dur":5.4}
  {"t":"check","eyebrow":"SINAL 1 DE 4","sinal":"frase-sinal","desc":"explicação curta","dica":"linha dourada opcional"}
  {"t":"escolha","eyebrow":"PERGUNTA 1 DE 4","pergunta":"...","opcoes":[{"letra":"A","rotulo":"página","texto":"..."},{...}],"dica":"...","certa":0}  (certa = índice do cartão com contorno dourado)
  {"t":"pergunta","eyebrow":"PERGUNTA 1 DE 5","pergunta":"...","porque":"por que perguntar","rotulo":"NA AAS","resposta":"R$ 600","sub":"linha menor opcional"}
  {"t":"cta","linhas":["Sua marca merece","ser extraordinária."],"botao":"PEÇA SEU ORÇAMENTO","dur":3.4}
TEMA (opcional): {"tema":{"acc":[r,g,b],"acc2":[...],"texto":[...],"muted":[...],"bg":[...],"glow":[...],"linha":[...],"btn_txt":[...]}} — cores do projeto.
RODAPÉ (opcional): {"rodape":"Saiba mais: clique no link da bio"} — selo fixo em todas as cenas (menos capa e cta).
CAPA (obrigatória, vira o 1º quadro do Reel e a miniatura no feed):
  {"capa":{"eyebrow":"...","linhas":["...","..."],"ouro":[1],"selo":"VÍDEO DE 20s"}}  — sem "capa", usa a 1ª cena já montada.
  {"capa":{"estilo":"impacto","etiqueta":"ERRO Nº 1","linhas":["SÓ","INSTAGRAM","NÃO","BASTA"],"marca":[1],"projeto":"brasa-burger","seta":true}}
    — capa de impacto (PADRÃO desde 19/12): letras gigantes, faixa amarela, site real no celular; ver desenhar_capa_impacto.
  "capa_dur": 0.5  (opcional, padrão 1.0 s) — tempo da capa parada no início; a capa continua sendo o 1º quadro.
Roteiro de carrossel: {"slides": [ ...mesmos tipos, sem dur; "portfolio" usa 1 projeto: "projeto":"..." ]}
"""
import json, math, os, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(AQUI) + '/'
GOLD = (212, 175, 112); GOLD2 = (236, 206, 150); CREAM = (243, 236, 224)
MUTED = (168, 160, 148); BG = (9, 9, 12)
GLOW = (120, 88, 40); LINHA = (60, 48, 30); BTN_TXT = (22, 17, 10)

def aplicar_tema(t):
    """Tema de cores por projeto: {"acc","acc2","texto","muted","bg","glow","linha","btn_txt"} em [r,g,b]."""
    global GOLD, GOLD2, CREAM, MUTED, BG, GLOW, LINHA, BTN_TXT
    if not t: return
    g = lambda k, d: tuple(t[k]) if k in t else d
    GOLD, GOLD2, CREAM, MUTED = g('acc', GOLD), g('acc2', GOLD2), g('texto', CREAM), g('muted', MUTED)
    BG, GLOW, LINHA, BTN_TXT = g('bg', BG), g('glow', GLOW), g('linha', LINHA), g('btn_txt', BTN_TXT)
SERIF = '/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf'
SERIF_I = '/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf'
BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
SEMI = '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf'
MED = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
REG = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
SYM = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

PROJETOS = {
    'adao-rosa-monteiro': ('MÚSICA · CONTRATAÇÃO DE SHOWS', 'Adão Rosa Monteiro'),
    'vanessa-oliveira': ('AUTOCONHECIMENTO · MARCA PESSOAL', 'Vanessa Oliveira'),
    'christian-gois': ('SAÚDE · PSICANÁLISE', 'Christian Gois'),
    'mesa-rosa': ('GASTRONOMIA · CATÁLOGO', 'Mesa Rosa'),
    'denise-resende': ('MARCA PESSOAL · DIGITAL', 'Denise Resende'),
    'brasa-burger': ('GASTRONOMIA · HAMBURGUERIA', 'Brasa Burger'),
    'jazz-quilombola': ('MÚSICA · SOUL, FUNK, BLUES E JAZZ', 'Jazz de Quilombolas'),
}

_F = {}
def font(p, s):
    k = (p, int(s))
    if k not in _F: _F[k] = ImageFont.truetype(p, int(s))
    return _F[k]
def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def clamp(t): return max(0, min(1, t))

def fundo(W, H, seed=0):
    bg = Image.new('RGB', (W, H), BG)
    g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    if seed % 2 == 0:
        d.ellipse((-W * .3, H * .1, W * .85, H * .68), fill=70); d.ellipse((W * .4, H * .58, W * 1.4, H * 1.15), fill=45)
    else:
        d.ellipse((W * .2, -H * .2, W * 1.3, H * .5), fill=65); d.ellipse((-W * .4, H * .6, W * .7, H * 1.2), fill=40)
    g = g.filter(ImageFilter.GaussianBlur(W * .2))
    bg = Image.composite(Image.new('RGB', (W, H), GLOW), bg, g)
    d = ImageDraw.Draw(bg)
    for i in range(3): d.line((-100 + i * 6, H * .78 + i * 3, W + 200, H * .47 + i * 3), fill=LINHA, width=1)
    return bg

class Tela:
    def __init__(self, base): self.img = base.copy().convert('RGBA'); self.W, self.H = base.size
    def layer(self):
        L = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
    def put(self, L): self.img.alpha_composite(L)
    def centro(self, y, txt, f, cor, a=1.0, dy=0):
        if a <= 0: return
        L, d = self.layer(); w = d.textlength(txt, font=f)
        d.text(((self.W - w) / 2, y + dy), txt, font=f, fill=cor + (int(255 * a),)); self.put(L)
    def eyebrow(self, y, txt, a, cor=GOLD, size=26):
        if a <= 0 or not txt: return
        L, d = self.layer(); f = font(SEMI, size); sp = size * .27
        ws = [d.textlength(c, font=f) for c in txt.upper()]; tot = sum(ws) + sp * (len(ws) - 1)
        x = (self.W - tot) / 2
        for c, w in zip(txt.upper(), ws): d.text((x, y), c, font=f, fill=cor + (int(255 * a),)); x += w + sp
        self.put(L)

def quebrar(d, txt, f, maxw):
    out, cur = [], ''
    for w in txt.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: out.append(cur)
            cur = w
    if cur: out.append(cur)
    return out

def linhas_ajustadas(linhas, ouro, maxw, size, minsize):
    """Ajusta tamanho e quebra para caber na largura."""
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    s = size
    while True:
        f = font(SERIF, s); res = []
        for i, ln in enumerate(linhas):
            for q in quebrar(tmp, ln, f, maxw): res.append((q, i in ouro))
        if len(res) <= max(len(linhas), 6) or s <= minsize: return res, f, s
        s -= 6

_PH = {}
def celular(nome, PW=560, PH=1000):
    if (nome, PW) in _PH: return _PH[(nome, PW)]
    src = SITE + nome + '-mobile.webp'
    sc = Image.open(src).convert('RGB').resize((PW - 36, PH - 36), Image.LANCZOS)
    ph = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, PW - 1, PH - 1), int(PW * .114), fill=(14, 13, 12, 255), outline=GOLD + (255,), width=3)
    m = Image.new('L', sc.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sc.size[0] - 1, sc.size[1] - 1), int(PW * .086), fill=255)
    ph.paste(sc, (18, 18), m)
    d.rounded_rectangle((PW / 2 - 70, 30, PW / 2 + 70, 52), 11, fill=(10, 10, 10, 255))
    sh = Image.new('RGBA', (PW + 160, PH + 160), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((80, 100, PW + 80, PH + 80), 64, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(40)); sh.alpha_composite(ph, (80, 80))
    _PH[(nome, PW)] = sh; return sh

# ---------------- desenho de cenas (u = progresso 0..1 da cena, fo = fade-out) ----------------
def cena_texto(T, c, s, dur, fo, cy):
    W = T.W; size = c.get('size', 108)
    res, f, sz = linhas_ajustadas(c['linhas'], set(c.get('ouro', [])), W - 160, size, 64)
    lh = sz * 1.18; total = len(res) * lh
    y0 = cy - total / 2 + 30
    T.eyebrow(y0 - 110, c.get('eyebrow', ''), ease(s / .5) * fo)
    for k, (ln, g) in enumerate(res):
        a = ease((s - .25 - k * .28) / .55) * fo
        T.centro(y0 + k * lh, ln, f, GOLD2 if g else CREAM, a, dy=(1 - a if fo == 1 else 0) * 36)
    if c.get('sub'):
        T.centro(y0 + total + 50, c['sub'], font(MED, c.get('size_sub', 38)), MUTED, ease((s - .9) / .5) * fo)

def cena_lista(T, c, s, dur, fo, cy):
    W = T.W; itens = c['itens']; n = len(itens); gap = 150 if T.H > 1500 else 120
    y0 = cy - n * gap / 2
    T.eyebrow(y0 - 120, c.get('eyebrow', ''), ease(s / .4) * fo)
    for k, it in enumerate(itens):
        a = ease((s - .3 - k * c.get('passo', .4)) / .45) * fo
        if a <= 0: continue
        L, d = T.layer(); y = y0 + k * gap; x0 = 130 + (1 - a) * 40
        f = font(MED, 52 if len(it) < 30 else 44)
        d.line((x0, y + gap - 32, W - 130, y + gap - 32), fill=(255, 255, 255, int(28 * a)), width=2)
        d.text((x0, y + 22), '✦', font=font(SYM, 40), fill=GOLD + (int(255 * a),))
        d.text((x0 + 76, y + 16), it, font=f, fill=CREAM + (int(255 * a),)); T.put(L)

def cena_numero(T, c, s, dur, fo, cy):
    T.eyebrow(cy - 330, c.get('eyebrow', ''), ease(s / .4) * fo)
    a = ease((s - .2) / .6) * fo
    T.centro(cy - 240, c['grande'], font(SERIF, c.get('size', 230)), GOLD, a, dy=(1 - a) * 30)
    for k, ln in enumerate(c.get('linhas', [])):
        T.centro(cy + 60 + k * 90, ln, font(SERIF, 72), CREAM if k == 0 else MUTED, ease((s - .6 - k * .25) / .5) * fo)

def cena_passos(T, c, s, dur, fo, cy):
    W = T.W; itens = c['itens']; n = len(itens); gap = 230 if T.H > 1500 else 200
    y0 = cy - n * gap / 2
    T.eyebrow(y0 - 110, c.get('eyebrow', ''), ease(s / .4) * fo)
    for k, (tit, desc) in enumerate(itens):
        a = ease((s - .3 - k * .45) / .45) * fo
        if a <= 0: continue
        L, d = T.layer(); y = y0 + k * gap
        d.text((130, y), f'{k + 1:02d}', font=font(SERIF, 96), fill=GOLD + (int(255 * a),))
        d.text((300, y + 8), tit, font=font(SEMI, 54), fill=CREAM + (int(255 * a),))
        for j, q in enumerate(quebrar(d, desc, font(REG, 36), W - 430)[:2]):
            d.text((300, y + 82 + j * 46), q, font=font(REG, 36), fill=MUTED + (int(255 * a),))
        T.put(L)

def cena_cta(T, c, s, dur, fo, cy):
    W = T.W
    a = ease(s / .5) * fo
    T.centro(cy - 520, 'AAS.', font(BOLD, 170), GOLD, a)
    T.eyebrow(cy - 310, 'TECNOLOGIA & EDITORIAL', a)
    ls = c.get('linhas', ['Sua marca merece', 'ser extraordinária.'])
    for k, ln in enumerate(ls):
        T.centro(cy - 170 + k * 100, ln, font(SERIF, 86), GOLD2 if k == len(ls) - 1 else CREAM, ease((s - .4) / .5) * fo)
    a3 = ease((s - .9) / .5) * fo
    if a3 > 0:
        L, d = T.layer(); txt = c.get('botao', 'PEÇA SEU ORÇAMENTO'); f = font(SEMI, 40)
        bw = max(640, d.textlength(txt, font=f) + 120); bh = 120; bx = (W - bw) / 2; by = cy + 90
        d.rounded_rectangle((bx, by, bx + bw, by + bh), 6, fill=GOLD + (int(255 * a3),))
        tw = d.textlength(txt, font=f); d.text(((W - tw) / 2, by + 36), txt, font=f, fill=BTN_TXT + (int(255 * a3),))
        T.put(L)
        T.centro(cy + 250, c.get('rodape', 'Link na bio  ·  aastecnologiaeditorial.com.br'), font(REG, 34), MUTED, a3)

def cena_mito(T, c, s, dur, fo, cy):
    """Mito x verdade: mito riscado no alto, verdade com destaque dourado embaixo (bloco centrado em cy)."""
    W = T.W; a = ease(s / .5) * fo; a2 = ease((s - .5) / .5) * fo
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    fm = font(SERIF_I, c.get('size_mito', 80)); fv = font(MED, c.get('size_verdade', 42))
    fd = font(SERIF, c.get('size', 150)) if c.get('destaque') else None
    lm = quebrar(tmp, c['mito'], fm, W - 200)
    lv = [quebrar(tmp, ln, fv, W - 220) for ln in c.get('verdade', [])]
    h = 80 + len(lm) * fm.size * 1.2 + 100 + 60 + (fd.size * 1.3 if fd else 0) + sum(len(x) * fv.size * 1.4 + 14 for x in lv)
    top = cy - h / 2 + 10
    T.eyebrow(top, c.get('eyebrow', 'MITO'), a)
    L, d = T.layer(); y = top + 80
    for q in lm:
        w = d.textlength(q, font=fm); x = (W - w) / 2
        d.text((x, y), q, font=fm, fill=MUTED + (int(235 * a),))
        d.line((x - 10, y + fm.size * .62, x + w + 10, y + fm.size * .62), fill=GOLD + (int(230 * a),), width=5)
        y += fm.size * 1.2
    d.line((W / 2 - 60, y + 50, W / 2 + 60, y + 50), fill=GOLD + (int(160 * a),), width=2)
    T.put(L); y += 100
    T.eyebrow(y, c.get('rotulo', 'VERDADE'), a2, cor=GOLD2); y += 60
    if fd: T.centro(y, c["destaque"], fd, GOLD, a2); y += fd.size * 1.3
    L, d = T.layer()
    for grupo in lv:
        for q in grupo:
            w = d.textlength(q, font=fv); d.text(((W - w) / 2, y), q, font=fv, fill=CREAM + (int(255 * a2),)); y += fv.size * 1.4
        y += 14
    T.put(L)

def cena_versus(T, c, s, dur, fo, cy):
    """Comparação lado a lado: dois cartões (rótulo, 'a partir de', preço, itens), o 2º entra depois."""
    W = T.W; tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    T.eyebrow(cy - 560, c.get('eyebrow', ''), ease(s / .4) * fo)
    cw, gap = 450, 40; x0s = [(W - 2 * cw - gap) / 2, (W + gap) / 2]
    fi = font(MED, c.get('size_itens', 38)); fp = font(SERIF, 112); fr = font(SEMI, 24); fa = font(REG, 30)
    blocos = []
    for lado in c['lados']:
        its = [quebrar(tmp, it, fi, cw - 110) for it in lado.get('itens', [])]
        blocos.append(its)
    hi = max(sum(len(x) * fi.size * 1.3 + 26 for x in its) for its in blocos)
    h = 70 + 50 + fp.size * 1.15 + 40 + hi + 40; top = cy - h / 2 - 20
    for k, (lado, its) in enumerate(zip(c['lados'], blocos)):
        a = ease((s - .3 - k * .7) / .5) * fo
        if a <= 0: continue
        x0 = x0s[k]; dy = (1 - a) * 50 if fo == 1 else 0
        L, d = T.layer(); y = top + dy
        dest = lado.get('destaque', k == 1)
        d.rounded_rectangle((x0, y, x0 + cw, y + h), 18, fill=(20, 18, 15, int(200 * a)),
                            outline=(GOLD if dest else (90, 80, 64)) + (int(255 * a),), width=3 if dest else 2)
        lab = lado['rotulo'].upper(); sp = 5
        ws = [d.textlength(ch, font=fr) for ch in lab]; tot = sum(ws) + sp * (len(ws) - 1); xx = x0 + (cw - tot) / 2
        for ch, w in zip(lab, ws): d.text((xx, y + 44), ch, font=fr, fill=GOLD2 + (int(255 * a),)); xx += w + sp
        yy = y + 100
        if lado.get('pre'):
            w = d.textlength(lado['pre'], font=fa); d.text((x0 + (cw - w) / 2, yy), lado['pre'], font=fa, fill=MUTED + (int(255 * a),)); yy += 42
        w = d.textlength(lado['grande'], font=fp); d.text((x0 + (cw - w) / 2, yy), lado['grande'], font=fp, fill=GOLD + (int(255 * a),))
        yy += fp.size * 1.15 + 20
        d.line((x0 + 50, yy, x0 + cw - 50, yy), fill=(255, 255, 255, int(40 * a)), width=2); yy += 34
        for j, grupo in enumerate(its):
            ai = ease((s - .7 - k * .7 - j * .25) / .4) * fo
            d.text((x0 + 44, yy + 2), '✦', font=font(SYM, 30), fill=GOLD + (int(255 * ai),))
            for q in grupo:
                d.text((x0 + 92, yy), q, font=fi, fill=CREAM + (int(255 * ai),)); yy += fi.size * 1.3
            yy += 26
        T.put(L)
    if c.get('rodape'):
        T.centro(top + h + 60, c['rodape'], font(SERIF_I, 56), CREAM, ease((s - 2.2) / .5) * fo)

def cena_check(T, c, s, dur, fo, cy):
    """Sinal de checklist: caixa marcada dourada, frase-sinal em serifa, explicação curta e dica (bloco centrado em cy)."""
    W = T.W; a = ease(s / .5) * fo; a2 = ease((s - .5) / .5) * fo
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    fs = font(SERIF, c.get('size', 78)); fd = font(MED, c.get('size_desc', 40)); fk = font(SERIF_I, 44)
    ls = quebrar(tmp, c['sinal'], fs, W - 200); ld = quebrar(tmp, c.get('desc', ''), fd, W - 240) if c.get('desc') else []
    box = 130
    h = 70 + box + 70 + len(ls) * fs.size * 1.2 + 70 + len(ld) * fd.size * 1.45 + (110 if c.get('dica') else 0)
    top = cy - h / 2
    T.eyebrow(top, c.get('eyebrow', ''), a)
    L, d = T.layer(); y = top + 70; bx = (W - box) / 2
    d.rounded_rectangle((bx, y, bx + box, y + box), 14, outline=GOLD + (int(255 * a),), width=5)
    d.line((bx + 30, y + 68, bx + 56, y + 96, bx + 104, y + 36), fill=GOLD2 + (int(255 * a2),), width=12, joint='curve')
    y += box + 70
    for q in ls:
        w = d.textlength(q, font=fs); d.text(((W - w) / 2, y), q, font=fs, fill=CREAM + (int(255 * a),)); y += fs.size * 1.2
    d.line((W / 2 - 60, y + 30, W / 2 + 60, y + 30), fill=GOLD + (int(160 * a),), width=2); y += 70
    for q in ld:
        w = d.textlength(q, font=fd); d.text(((W - w) / 2, y), q, font=fd, fill=MUTED + (int(255 * a2),)); y += fd.size * 1.45
    if c.get('dica'):
        y += 50; w = d.textlength(c['dica'], font=fk); d.text(((W - w) / 2, y), c['dica'], font=fk, fill=GOLD2 + (int(255 * a2),))
    T.put(L)

def cena_escolha(T, c, s, dur, fo, cy):
    """Quiz A/B: pergunta em serifa e duas opções em cartões (letra, texto, rótulo do resultado) + dica (bloco centrado em cy)."""
    W = T.W; a = ease(s / .5) * fo; tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    fq = font(SERIF, c.get('size', 74)); fo_ = font(MED, c.get('size_op', 38)); fl = font(BOLD, 44); fr = font(SEMI, 22); fk = font(SERIF_I, 44)
    lq = quebrar(tmp, c['pergunta'], fq, W - 180)
    cw = W - 160; x0 = 80; tw = cw - 200
    ops = [(o, quebrar(tmp, o['texto'], fo_, tw)) for o in c['opcoes']]
    hc = [max(150, 96 + len(q) * fo_.size * 1.35 + 20) for o, q in ops]
    h = 70 + len(lq) * fq.size * 1.2 + 60 + sum(hc) + 36 * (len(ops) - 1) + (110 if c.get('dica') else 0)
    top = cy - h / 2
    T.eyebrow(top, c.get('eyebrow', ''), a)
    L, d = T.layer(); y = top + 70
    for q in lq:
        w = d.textlength(q, font=fq); d.text(((W - w) / 2, y), q, font=fq, fill=CREAM + (int(255 * a),)); y += fq.size * 1.2
    y += 60
    for k, ((o, q), hh) in enumerate(zip(ops, hc)):
        ak = ease((s - .4 - k * .3) / .5) * fo
        d.rounded_rectangle((x0, y, x0 + cw, y + hh), 16, fill=(20, 18, 15, int(210 * ak)), outline=(GOLD if k == c.get('certa', 0) else (110, 96, 72)) + (int(255 * ak),), width=2)
        cx, ccy = x0 + 70, y + hh / 2
        d.ellipse((cx - 38, ccy - 38, cx + 38, ccy + 38), outline=GOLD + (int(255 * ak),), width=3)
        lt = o.get('letra', 'ABCDEF'[k]); lw = d.textlength(lt, font=fl); d.text((cx - lw / 2, ccy - 30), lt, font=fl, fill=GOLD2 + (int(255 * ak),))
        lab = ('→ ' + o.get('rotulo', '')).upper(); sp = 4
        ws = [d.textlength(ch, font=fr) for ch in lab]; xx = x0 + 140
        for ch, w in zip(lab, ws): d.text((xx, y + 30), ch, font=fr, fill=GOLD + (int(255 * ak),)); xx += w + sp
        yy = y + 72
        for ln in q: d.text((x0 + 140, yy), ln, font=fo_, fill=CREAM + (int(255 * ak),)); yy += fo_.size * 1.35
        y += hh + 36
    if c.get('dica'):
        y += 40; w = d.textlength(c['dica'], font=fk); d.text(((W - w) / 2, y), c['dica'], font=fk, fill=GOLD2 + (int(255 * a),))
    T.put(L)

def cena_pergunta(T, c, s, dur, fo, cy):
    """Pergunta + resposta: aspas douradas, pergunta em serifa itálica, por que perguntar e cartão de resposta (bloco centrado em cy)."""
    W = T.W; a = ease(s / .5) * fo; a2 = ease((s - .5) / .5) * fo; a3 = ease((s - 1.0) / .5) * fo
    tmp = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    fq = font(SERIF_I, c.get('size', 82)); fp = font(MED, c.get('size_desc', 38))
    fr = font(SEMI, 24); fa = font(SERIF, c.get('size_resp', 58)); fs = font(REG, 32)
    lq = quebrar(tmp, c['pergunta'], fq, W - 180)
    lp = quebrar(tmp, c.get('porque', ''), fp, W - 240) if c.get('porque') else []
    cw = W - 180; la = quebrar(tmp, c['resposta'], fa, cw - 100)
    lsub = quebrar(tmp, c.get('sub', ''), fs, cw - 100) if c.get('sub') else []
    hc = 70 + 40 + len(la) * fa.size * 1.2 + (len(lsub) * fs.size * 1.4 + 16 if lsub else 0) + 40
    h = 60 + 110 + len(lq) * fq.size * 1.2 + 40 + len(lp) * fp.size * 1.45 + 60 + hc
    top = cy - h / 2
    T.eyebrow(top, c.get('eyebrow', ''), a)
    L, d = T.layer(); y = top + 60
    fqq = font(SERIF, 200); w = d.textlength('“', font=fqq)
    d.text(((W - w) / 2, y - 40), '“', font=fqq, fill=GOLD + (int(255 * a),)); y += 110
    for q in lq:
        w = d.textlength(q, font=fq); d.text(((W - w) / 2, y), q, font=fq, fill=CREAM + (int(255 * a),)); y += fq.size * 1.2
    y += 40
    for q in lp:
        w = d.textlength(q, font=fp); d.text(((W - w) / 2, y), q, font=fp, fill=MUTED + (int(255 * a2),)); y += fp.size * 1.45
    y += 60; x0 = (W - cw) / 2
    d.rounded_rectangle((x0, y, x0 + cw, y + hc), 18, fill=(28, 22, 14, int(230 * a3)), outline=GOLD + (int(255 * a3),), width=3)
    rot = c.get('rotulo', 'NA AAS'); sp = 6; ws = [d.textlength(ch, font=fr) for ch in rot]
    xx = (W - (sum(ws) + sp * (len(ws) - 1))) / 2
    for ch, wch in zip(rot, ws): d.text((xx, y + 40), ch, font=fr, fill=GOLD + (int(255 * a3),)); xx += wch + sp
    yy = y + 40 + 50
    for q in la:
        w = d.textlength(q, font=fa); d.text(((W - w) / 2, yy), q, font=fa, fill=GOLD2 + (int(255 * a3),)); yy += fa.size * 1.2
    if lsub:
        yy += 16
        for q in lsub:
            w = d.textlength(q, font=fs); d.text(((W - w) / 2, yy), q, font=fs, fill=CREAM + (int(220 * a3),)); yy += fs.size * 1.4
    T.put(L)

CENAS = {'texto': cena_texto, 'lista': cena_lista, 'numero': cena_numero, 'passos': cena_passos, 'cta': cena_cta, 'mito': cena_mito, 'versus': cena_versus, 'check': cena_check, 'escolha': cena_escolha, 'pergunta': cena_pergunta}


# ---------------- CAPA IMPACTO (feita para parar a rolagem no feed) ----------------
AMARELO = (255, 204, 41); BRANCO = (255, 255, 255); VERMELHO = (235, 64, 52)
def _seta(d, x0, y0, x1, y1, cor, w=16):
    d.line((x0, y0, x1, y1), fill=cor, width=w)
    ang = math.atan2(y1 - y0, x1 - x0); s = w * 3.2
    pts = [(x1 + math.cos(ang) * s * .6, y1 + math.sin(ang) * s * .6),
           (x1 + math.cos(ang + 2.5) * s, y1 + math.sin(ang + 2.5) * s),
           (x1 + math.cos(ang - 2.5) * s, y1 + math.sin(ang - 2.5) * s)]
    d.polygon(pts, fill=cor)

def desenhar_capa_impacto(c, W=1080, H=1920):
    """capa {"estilo":"impacto","linhas":["SEU SITE","ESPANTA","CLIENTE?"],"marca":[1],
    "etiqueta":"ERRO Nº 1","projeto":"brasa-burger","seta":true,"risco":false}
    linhas: 2–4 linhas CURTAS (1–2 palavras), letras grossas gigantes; marca = linhas em faixa amarela.
    projeto: celular com site real (chave de PROJETOS) na parte de baixo; risco: X vermelho sobre o celular
    (para 'antes'/erro). Tudo dentro do recorte 3:4 do feed (y 240–1680)."""
    img = Image.new('RGB', (W, H), (14, 14, 16))
    g = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(g)
    dg.ellipse((-W * .2, H * .45, W * 1.2, H * 1.1), fill=110); g = g.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(Image.new('RGB', (W, H), (70, 52, 18)), img, g).convert('RGBA')
    top, bot = 240, 1680
    proj = c.get('projeto')
    linhas = [s.upper() for s in c['linhas']]; marca = set(c.get('marca', []))
    tmpd = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    sz = min(c.get('size', 170), int(660 / (len(linhas) * 1.08)))
    while sz > 90 and max(tmpd.textlength(s, font=font(BOLD, sz)) for s in linhas) > W - 150: sz -= 6
    y_txt = top + (150 if c.get('etiqueta') else 70)
    y_fim = y_txt + len(linhas) * sz * 1.08 + (80 if c.get('sub') else 0)
    if proj:
        ph = celular(proj, 600, 1070).rotate(-7, resample=Image.BICUBIC, expand=True)
        px, py = int(W - ph.size[0] + 40), int(max(bot - ph.size[1] * .62, y_fim + 10))
        img.alpha_composite(ph, (px, py))
        if c.get('risco'):
            L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            cx, cy = W - 300, bot - 260
            d.line((cx - 170, cy - 170, cx + 170, cy + 170), fill=VERMELHO + (255,), width=34)
            d.line((cx + 170, cy - 170, cx - 170, cy + 170), fill=VERMELHO + (255,), width=34)
            img.alpha_composite(L)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = font(BOLD, sz); lh = sz * 1.08; x0 = 70
    y = y_txt
    for i, s in enumerate(linhas):
        w = d.textlength(s, font=f)
        if i in marca:
            d.rectangle((x0 - 22, y + sz * .10, x0 + w + 22, y + sz * 1.06), fill=AMARELO + (255,))
            d.text((x0, y - sz * .02), s, font=f, fill=(12, 12, 12, 255))
        else:
            d.text((x0 + 5, y + 5), s, font=f, fill=(0, 0, 0, 160))
            d.text((x0, y - sz * .02), s, font=f, fill=BRANCO + (255,))
        y += lh
    if c.get('sub'):
        d.text((x0, y + 20), c['sub'], font=font(SEMI, 46), fill=BRANCO + (230,))
    if c.get('seta') and proj:
        _seta(d, x0 + 30, min(y + 90, bot - 260), px + 95, min(py + 330, bot - 150), AMARELO + (255,), 18)
    d.text((x0, bot - 90), 'AAS.', font=font(BOLD, 46), fill=AMARELO + (255,))
    img.alpha_composite(L)
    if c.get('etiqueta'):
        fe = font(BOLD, 44); tmp = ImageDraw.Draw(Image.new('RGB', (1, 1)))
        tw = tmp.textlength(c['etiqueta'].upper(), font=fe)
        E = Image.new('RGBA', (int(tw + 70), 90), (0, 0, 0, 0)); de = ImageDraw.Draw(E)
        de.rounded_rectangle((0, 0, E.size[0] - 1, 89), 16, fill=VERMELHO + (255,))
        de.text((35, 16), c['etiqueta'].upper(), font=fe, fill=BRANCO + (255,))
        E = E.rotate(4, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(E, (x0 - 10, top + 20))
    return img.convert('RGB')

# ---------------- CAPA (1º quadro do Reel = miniatura no feed; nunca preto) ----------------
def desenhar_capa(rot, W=1080, H=1920):
    c = rot.get('capa')
    if c and c.get('estilo') == 'impacto': return desenhar_capa_impacto(c, W, H)
    T = Tela(fundo(W, H, 0))
    L, d = T.layer()
    # moldura dourada dentro da área que aparece no feed (recorte 3:4 central)
    top, bot = int(H / 2 - W * 2 / 3) + 40, int(H / 2 + W * 2 / 3) - 40
    d.rectangle((60, top, W - 60, bot), outline=GOLD + (150,), width=2)
    for (x, y, dx, dy) in [(60, top, 1, 1), (W - 60, top, -1, 1), (60, bot, 1, -1), (W - 60, bot, -1, -1)]:
        d.line((x, y, x + 70 * dx, y), fill=GOLD + (255,), width=5); d.line((x, y, x, y + 70 * dy), fill=GOLD + (255,), width=5)
    d.text((110, top + 60), 'AAS.', font=font(BOLD, 40), fill=GOLD + (255,))
    selo = (c or {}).get('selo', 'ASSISTA ATÉ O FIM')
    fs = font(SEMI, 24); w = d.textlength(selo, font=fs)
    d.rounded_rectangle((W - 110 - w - 44, top + 56, W - 110, top + 106), radius=25, outline=GOLD + (200,), width=2)
    d.text((W - 110 - w - 22, top + 68), selo, font=fs, fill=GOLD2 + (255,))
    T.put(L)
    if c:
        res, f, sz = linhas_ajustadas(c['linhas'], set(c.get('ouro', [])), W - 220, c.get('size', 116), 70)
        lh = sz * 1.16; total = len(res) * lh; y0 = H / 2 - total / 2 + 20
        if c.get('eyebrow'): T.eyebrow(y0 - 100, c['eyebrow'], 1)
        for k, (ln, g) in enumerate(res): T.centro(y0 + k * lh, ln, f, GOLD2 if g else CREAM, 1)
        if c.get('sub'): T.centro(y0 + total + 46, c['sub'], font(MED, 38), MUTED, 1)
    else:
        c0 = rot['cenas'][0]
        if c0['t'] in CENAS: CENAS[c0['t']](T, c0, 99, 99, 1, H / 2)
    L, d = T.layer()
    hint = 'toque para assistir  ▶'; fh = font(MED, 28); d.text(((W - d.textlength(hint, font=fh)) / 2, bot - 90), hint, font=fh, fill=GOLD + (220,))
    T.put(L)
    return T.img.convert('RGB')

# ---------------- RODAPÉ FIXO (chamada para o link da bio, acima da área coberta pela legenda do Instagram) ----------------
def desenhar_rodape(T, txt, a, y=1470):
    if a <= 0 or not txt: return
    L, d = T.layer(); f = font(SEMI, 34); w = d.textlength(txt, font=f); pw = w + 110; x = (T.W - pw) / 2
    d.rounded_rectangle((x, y, x + pw, y + 78), 39, fill=BG + (int(200 * a),), outline=GOLD + (int(255 * a),), width=3)
    d.text((x + 55, y + 19), txt, font=f, fill=GOLD2 + (int(255 * a),)); T.put(L)

# ---------------- REEL ----------------
def reel(rot, saida):
    W, H, FPS = 1080, 1920, 30
    cenas = rot['cenas']; tl = []; CAPA = float(rot.get('capa_dur', 1.0)); t = CAPA
    capa = desenhar_capa(rot, W, H); capa.save(os.path.splitext(saida)[0] + '-capa.jpg', quality=92)
    for c in cenas:
        d = c.get('por', 1.4) * len(c['projetos']) + .6 if c['t'] == 'portfolio' else c.get('dur', 3.4)
        tl.append((t, d, c)); t += d
    DUR = t; N = int(DUR * FPS)
    bases = [fundo(W, H, 0), fundo(W, H, 1)]
    tmp = saida + '.silent.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(N):
        tt = i / FPS
        if tt < CAPA:  # capa parada; dissolve para a 1ª cena nos últimos 0,3 s (ou menos, se capa_dur for curta)
            fd = min(.3, CAPA / 2); kf = clamp((tt - (CAPA - fd)) / fd)
            if kf <= 0: p.stdin.write(capa.tobytes()); continue
        idx = max([j for j, (t0, d, c) in enumerate(tl) if t0 <= tt] or [0])
        t0, d, c = tl[idx]; s = tt - t0
        T = Tela(bases[idx % 2])
        fo = 1 - ease((s - (d - .4)) / .4) if idx < len(tl) - 1 else 1
        if c['t'] == 'portfolio':
            T.eyebrow(170, c.get('eyebrow', 'PROJETOS EM DESTAQUE'), ease(s / .5) * fo)
            seg = c.get('por', 1.4); projs = c['projetos']
            k = min(len(projs) - 1, int(s / seg)); u = (s - k * seg) / seg; last = k == len(projs) - 1
            ph = celular(projs[k], 480, 857) if rot.get('rodape') else celular(projs[k])
            xin = (1 - ease(u / .25)) * 700; xout = 0 if last else ease((u - .85) / .15) * -700
            sc = 1 + .04 * min(u, 1.4)
            p2 = ph.resize((int(ph.size[0] * sc), int(ph.size[1] * sc)), Image.BILINEAR)
            if fo < 1: p2.putalpha(p2.getchannel('A').point(lambda v: int(v * fo)))
            T.img.alpha_composite(p2, (int((W - p2.size[0]) / 2 + xin + xout), 250 if rot.get('rodape') else 300))
            la = ease((u - .15) / .2) * (1 if last else 1 - ease((u - .85) / .15)) * fo
            cat, nome = PROJETOS[projs[k]]
            ny = 1265 if rot.get('rodape') else 1500
            T.eyebrow(ny, cat, la); T.centro(ny + 45, nome, font(SERIF, 76), CREAM, la)
        else:
            CENAS[c['t']](T, c, s, d, fo, H / 2 - (40 if rot.get('rodape') else 0))
        if c['t'] != 'cta': desenhar_rodape(T, rot.get('rodape'), ease((tt - CAPA) / .6))
        out = T.img.convert('RGB')
        if tt < CAPA:
            out = Image.blend(capa, out, kf)
        elif tt > DUR - .3:
            out = Image.blend(Image.new('RGB', (W, H), BG), out, clamp((DUR - tt) / .3))
        p.stdin.write(out.tobytes())
    p.stdin.close(); p.wait()
    trilha(DUR, saida + '.wav', rot.get('trilha', 0))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', saida + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-shortest', '-movflags', '+faststart', saida], check=True)
    os.remove(tmp); os.remove(saida + '.wav')
    return DUR

def trilha(dur, path, var=0):
    import numpy as np
    sr = 44100; t = np.arange(int(sr * dur)) / sr
    progs = [[[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]],
             [[261.63, 329.63, 392], [220, 261.63, 329.63], [174.61, 220, 261.63], [196, 246.94, 293.66]],
             [[293.66, 349.23, 440], [233.08, 293.66, 349.23], [261.63, 329.63, 392], [220, 277.18, 329.63]]]
    chords = progs[var % 3]; seg = dur / 4; out = np.zeros_like(t)
    for i, ch in enumerate(chords):
        s = int(i * seg * sr); e = int(min(dur, (i + 1) * seg + 1.2) * sr); tt = t[s:e] - i * seg
        env = np.minimum(1, tt / 1.2) * np.minimum(1, np.maximum(0, (seg + 1.2 - tt) / 1.2))
        for f in ch:
            for det in (-.6, .6): out[s:e] += .06 * env * np.sin(2 * np.pi * (f + det) * tt)
            out[s:e] += .02 * env * np.sin(2 * np.pi * f * 2 * tt)
    for k in range(int(dur / .75)):
        st = k * .75; ch = chords[min(3, int(st / seg))]; f = ch[k % 3] * 2
        s = int(st * sr); e = min(len(t), s + int(1.6 * sr)); tt = t[s:e] - st
        out[s:e] += .05 * np.exp(-tt * 3.2) * np.sin(2 * np.pi * f * tt) * (1 if k % 2 == 0 else .6)
    out *= np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2.0); out = out / np.max(np.abs(out)) * .7
    stv = np.stack([out, np.roll(out, int(.012 * sr))], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((stv * 32767).astype('<i2').tobytes())

# ---------------- CARROSSEL ----------------
def carrossel(rot, pasta):
    W, H = 1080, 1350; os.makedirs(pasta, exist_ok=True); arqs = []
    slides = rot['slides']; n = len(slides)
    for i, c in enumerate(slides):
        T = Tela(fundo(W, H, i))
        if c['t'] == 'portfolio':
            nome = c['projeto']; ph = celular(nome, 440, 786)
            T.eyebrow(90, c.get('eyebrow', 'PORTFÓLIO AAS'), 1)
            T.img.alpha_composite(ph, (int((W - ph.size[0]) / 2), 130))
            cat, tit = PROJETOS[nome]; T.eyebrow(1060, cat, 1); T.centro(1100, tit, font(SERIF, 70), CREAM)
            if c.get('legenda'): T.centro(1195, c['legenda'], font(REG, 32), MUTED)
        else:
            CENAS[c['t']](T, c, 99, 99, 1, H / 2 + (40 if c['t'] == 'cta' else 0))
        L, d = T.layer()
        d.text((60, H - 70), 'AAS.', font=font(BOLD, 34), fill=GOLD + (230,))
        pg = f'{i + 1}/{n}'; d.text((W - 60 - d.textlength(pg, font=font(MED, 28)), H - 64), pg, font=font(MED, 28), fill=MUTED + (220,))
        if i < n - 1:
            d.text((W - 60 - d.textlength('arraste  →', font=font(MED, 28)) - 90, H - 64), 'arraste  →', font=font(MED, 28), fill=GOLD + (200,))
        T.put(L)
        arq = os.path.join(pasta, f'slide-{i + 1:02d}.jpg'); T.img.convert('RGB').save(arq, quality=92); arqs.append(arq)
    return arqs

if __name__ == '__main__':
    modo, rp, saida = sys.argv[1], sys.argv[2], sys.argv[3]
    rot = json.load(open(rp, encoding='utf-8'))
    aplicar_tema(rot.get('tema'))
    if modo == 'reel': print('reel', reel(rot, saida), 's')
    else: print('\n'.join(carrossel(rot, saida)))
