"""Car-style SVG meters and page styling."""
import math


def point(angle, r):
    a = math.radians(angle - 90)
    return f"{100 + r * math.cos(a):.1f} {100 + r * math.sin(a):.1f}"


def gauge(title, value, low, high, text, color):
    share = min(max((value - low) / ((high - low) or 1), 0), 1)
    turn = -120 + 240 * share
    ticks = "".join(f'<path d="M{point(a, 72)}L{point(a, 80)}" stroke="#94a3b8" stroke-width="2"/>'
                    for a in range(-120, 121, 24))
    arc = f"M{point(-120, 86)}A86 86 0 1 1 {point(120, 86)}"
    return f'''<div class="meter"><svg viewBox="0 0 200 175" role="img" aria-label="{title}: {text}">
<path d="{arc}" fill="none" stroke="#334155" stroke-width="10"/>
<path d="{arc}" fill="none" stroke="{color}" stroke-width="10" pathLength="100" stroke-dasharray="{share * 100:.1f} 100"/>
{ticks}<line x1="100" y1="100" x2="100" y2="35" stroke="#ef4444" stroke-width="4" stroke-linecap="round"
style="transform-origin:100px 100px;transform:rotate({turn:.1f}deg);--to:{turn:.1f}deg;animation:sweep .9s ease-out"/>
<circle cx="100" cy="100" r="8" fill="#e2e8f0"/>
<text x="100" y="143" text-anchor="middle" fill="#fff" font-size="22" font-weight="700">{text}</text>
<text x="100" y="166" text-anchor="middle" fill="#cbd5e1" font-size="12">{title}</text></svg></div>'''


def panel(data, full):
    mpg, size = data.combined_mpg.mean(), data.engine_litres.mean()
    return ('<div class="cluster">'
            + gauge("Average MPG", mpg, full.combined_mpg.min(), full.combined_mpg.max(), f"{mpg:.1f}", "#22c55e")
            + gauge("Average engine (litres)", size, full.engine_litres.min(), full.engine_litres.max(), f"{size:.1f}", "#f59e0b")
            + gauge("Records matched", len(data), 0, len(full), f"{len(data):,}", "#38bdf8")
            + f'</div><p class="note">{data.make.nunique()} makes | MPG from {data.combined_mpg.min():.0f} '
              f'to {data.combined_mpg.max():.0f}</p>')


STYLE = """<style>
@keyframes sweep { from { transform: rotate(-120deg) } to { transform: rotate(var(--to)) } }
.hero { background: linear-gradient(120deg,#0f172a,#1e3a8a 60%,#b91c1c); border-radius: 16px; padding: 24px }
.hero h1, .hero p { color: #fff !important; margin: 4px 0 }
.cluster { display: flex; flex-wrap: wrap; justify-content: center; gap: 16px; background: #0f172a;
           border-radius: 90px 90px 20px 20px; padding: 18px }
.meter { flex: 1 1 200px; max-width: 280px }
.note { text-align: center }
img, svg { max-width: 100% }
@media (max-width: 640px) {
  .hero { padding: 14px }
  .hero h1 { font-size: 1.4rem }
  .cluster { gap: 4px; padding: 10px 4px; border-radius: 24px }
  .meter { flex: 1 1 30%; min-width: 0 }
}
</style>"""
