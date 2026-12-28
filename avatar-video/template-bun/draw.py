"""Characters and props, drawn in code. 我 = a steamed bun, 它 (the program) = an orange computer. Keep these two in every video."""
INK, YEL, RED, MINT, PAPER, ORG, GRN, PINK, PUR = "#1f2430", "#ffc93c", "#e4502f", "#bfe8d4", "#fff8ea", "#f07a3a", "#3f9d7c", "#f6a97f", "#8a6bb0"
MOUTH = {"smile": '<path d="M178 262q22 24 44 0" fill="none" stroke="#1f2430" stroke-width="9" stroke-linecap="round"/>',
         "oh": '<ellipse cx="200" cy="270" rx="14" ry="17" fill="#1f2430"/>',
         "flat": '<path d="M176 272q12-12 24 0t24 0" fill="none" stroke="#1f2430" stroke-width="9" stroke-linecap="round"/>',
         "talk": '<path d="M172 256h56q-4 38-28 38t-28-38z" fill="#1f2430"/><path d="M184 284q16-14 32 0q-16 16-32 0z" fill="#e4502f"/>'}

def bun(i, x, y, w, mouth="smile", la="M70 262q-44 18-50 62", ra="M330 262q44 18 50 62", extra=""):
    """我: a steamed bun. Parts #i-eyes #i-mouth #i-la #i-ra can move."""
    return f'''<svg class="ch" id="{i}" viewBox="-60 0 520 420" style="left:{x}px;top:{y}px;width:{w}px">
<ellipse cx="200" cy="396" rx="150" ry="14" fill="#1f2430" opacity=".16"/>
<path d="M150 356v32M250 356v32" stroke="#1f2430" stroke-width="16" stroke-linecap="round"/>
<path id="{i}-la" d="{la}" fill="none" stroke="#1f2430" stroke-width="16" stroke-linecap="round"/>
<path d="M200 48c20 0 30 18 46 30c70 40 118 104 118 184c0 76-70 104-164 104S36 338 36 262C36 182 84 118 154 78c16-12 26-30 46-30z" fill="#fffaf0" stroke="#1f2430" stroke-width="10" stroke-linejoin="round"/>
<path d="M200 60c-6 34-34 50-60 72M200 60c6 34 34 50 60 72M200 62v62" fill="none" stroke="#d9c7a3" stroke-width="9" stroke-linecap="round"/>
<path d="M66 300c30 40 84 50 134 50s104-10 134-50" fill="none" stroke="#efe0c2" stroke-width="12" stroke-linecap="round"/>
<g id="{i}-eyes"><circle cx="140" cy="214" r="17" fill="#1f2430"/><circle cx="260" cy="214" r="17" fill="#1f2430"/><circle cx="146" cy="208" r="6" fill="#fff"/><circle cx="266" cy="208" r="6" fill="#fff"/></g>
<ellipse cx="104" cy="256" rx="22" ry="13" fill="#ffb3a0"/><ellipse cx="296" cy="256" rx="22" ry="13" fill="#ffb3a0"/>
<g id="{i}-mouth">{MOUTH[mouth]}</g>
<path id="{i}-ra" d="{ra}" fill="none" stroke="#1f2430" stroke-width="16" stroke-linecap="round"/>{extra}</svg>'''

def bot(i, x, y, w, face="eyes", extra="", la="M60 240q-40 20-44 60", ra="M340 240q40 20 44 60"):
    """它 (Claude Code): an orange computer with a screen for a face."""
    f = {"eyes": f'<g id="{i}-eyes"><rect x="130" y="150" width="30" height="50" rx="10" fill="#ffc93c"/><rect x="240" y="150" width="30" height="50" rx="10" fill="#ffc93c"/></g><path d="M176 226h48" stroke="#ffc93c" stroke-width="10" stroke-linecap="round"/>',
         "happy": '<path d="M124 182q22-36 44 0M232 182q22-36 44 0M172 216q28 28 56 0" fill="none" stroke="#ffc93c" stroke-width="12" stroke-linecap="round"/>',
         "blind": '<path d="M176 236q24-16 48 0" fill="none" stroke="#ffc93c" stroke-width="10" stroke-linecap="round"/><path d="M52 150L348 138V196L52 204z" fill="#fff8ea" stroke="#1f2430" stroke-width="8"/><path d="M348 160l52-26M348 176l58 12" stroke="#1f2430" stroke-width="16" stroke-linecap="round"/>'}[face]
    return f'''<svg class="ch" id="{i}" viewBox="-60 0 520 420" style="left:{x}px;top:{y}px;width:{w}px">
<ellipse cx="200" cy="396" rx="150" ry="14" fill="#1f2430" opacity=".16"/>
<path d="M150 330v56M250 330v56" stroke="#1f2430" stroke-width="18" stroke-linecap="round"/>
<path id="{i}-la" d="{la}" fill="none" stroke="#1f2430" stroke-width="16" stroke-linecap="round"/>
<rect x="56" y="72" width="288" height="266" rx="44" fill="{ORG}" stroke="#1f2430" stroke-width="10"/>
<rect x="92" y="108" width="216" height="158" rx="24" fill="#1f2430"/>{f}
<circle cx="112" cy="302" r="10" fill="#1f2430"/><path d="M220 302h84" stroke="#1f2430" stroke-width="10" stroke-linecap="round"/>
<path d="M200 72V38" stroke="#1f2430" stroke-width="10"/><circle cx="200" cy="30" r="16" fill="#ffc93c" stroke="#1f2430" stroke-width="8"/>
<path id="{i}-ra" d="{ra}" fill="none" stroke="#1f2430" stroke-width="16" stroke-linecap="round"/>{extra}</svg>'''

ICON = {"tea": '<path d="M22 56h72v28q0 24-24 24H46q-24 0-24-24z" fill="#bfe8d4" stroke="#1f2430" stroke-width="7"/><path d="M94 64q22 0 16 20q-4 10-18 8" fill="none" stroke="#1f2430" stroke-width="7"/><path d="M46 40q-8-10 0-20M68 40q-8-10 0-20" fill="none" stroke="#1f2430" stroke-width="6" stroke-linecap="round"/>', "beer": '<rect x="24" y="34" width="60" height="72" rx="10" fill="#ffc93c" stroke="#1f2430" stroke-width="7"/><path d="M84 52h14q12 0 12 14v8q0 14-12 14H84" fill="none" stroke="#1f2430" stroke-width="7"/><path d="M20 38q4-20 22-16q12-14 26-2q22-2 20 18z" fill="#fff" stroke="#1f2430" stroke-width="7"/>',
        "phone": '<rect x="34" y="10" width="62" height="106" rx="14" fill="#bfe8d4" stroke="#1f2430" stroke-width="7"/><path d="M56 100h18M50 40h30M50 58h30" stroke="#1f2430" stroke-width="7" stroke-linecap="round"/>',
        "box": '<path d="M16 48h96v62H16z" fill="#f07a3a" stroke="#1f2430" stroke-width="7"/><path d="M10 26h108v24H10z" fill="#ffc93c" stroke="#1f2430" stroke-width="7"/><path d="M50 72h28" stroke="#1f2430" stroke-width="8" stroke-linecap="round"/>'}
def icon(n): return f'<svg viewBox="0 0 128 124">{ICON[n]}</svg>'
HAT = '<path d="M86 82q0-78 114-78t114 78z" fill="#ffe28a" stroke="#1f2430" stroke-width="10"/><path d="M62 84h276" stroke="#1f2430" stroke-width="18" stroke-linecap="round"/><path d="M200 6v44" stroke="#1f2430" stroke-width="10"/>'
HAND = '<path d="M38 112Q8 84 12 66q8-8 20 6V18q0-12 11-12t11 12v34q22-2 34 12q6 26-8 48z" fill="#fff" stroke="#1f2430" stroke-width="7" stroke-linejoin="round"/>'
# hat, glasses, bow, eyebrows: tells friends apart in `cast`
ACC = ['<path d="M112 92q88-70 176 0" fill="#3f9d7c" stroke="#1f2430" stroke-width="10"/><path d="M280 92h60" stroke="#1f2430" stroke-width="14" stroke-linecap="round"/>',
       '<path d="M112 214a30 30 0 1 0 60 0a30 30 0 1 0-60 0M232 214a30 30 0 1 0 60 0a30 30 0 1 0-60 0M172 210h60" fill="none" stroke="#1f2430" stroke-width="8"/>',
       '<path d="M200 66l-54-30v58zM200 66l54-30v58z" fill="#e4502f" stroke="#1f2430" stroke-width="8" stroke-linejoin="round"/>', '<path d="M108 176l46 10M292 176l-46 10" stroke="#1f2430" stroke-width="12" stroke-linecap="round"/>']
