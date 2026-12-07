"""Builds the home page (index.html), the page Google Play's emails link to ("Questions? Visit Useful Llamita").

One card per app on Google Play, from the same list as the testers page (testers/build_testers.py APPS), so names,
pitches, icons, screenshots and status always match it. Run after changing that list:   py -I build_home.py
Privacy, terms and delete-data links point at the existing pages; never change those pages' wording from here.
Joey, 7 Dec 2026 (via HQ): "Can we make our questions visit this page home page fancier. Put good graphics and make it
all updated and stuff".
"""
import html
import importlib.util
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("testers", os.path.join(ROOT, "testers", "build_testers.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)

# slug on the testers page -> folder of its policy pages on this site
PAGES = {"funspanol": "fun-and-efficient-language"}
EXTRA = {"road-camera": [("Speed camera locations", "road-camera/speed-cameras/")]}
HERO = ["road-camera", "antagonists", "funspanol"]  # the three phones in the header, left to right


def esc(s):
    return html.escape(s, quote=True)


def shots(slug):
    d = os.path.join(ROOT, "testers", "img", slug)
    fs = sorted((f for f in os.listdir(d) if f.startswith("shot-")), key=lambda f: int(f[5:].split(".")[0]))
    return [(f,) + T.jpeg_size(os.path.join(d, f)) for f in fs]


def portrait(slug):
    return next(s for s in shots(slug) if s[2] > s[1])


def links(a):
    folder = PAGES.get(a["slug"], a["slug"])
    es = a.get("lang") == "es"
    out = [("Política de privacidad" if es else "Privacy policy", folder + "/privacy/")]
    if os.path.isdir(os.path.join(ROOT, folder, "terms")):
        out.append(("Términos de uso" if es else "Terms of use", folder + "/terms/"))
    if os.path.isdir(os.path.join(ROOT, folder, "delete")):
        out.append(("Delete your data", folder + "/delete/"))
    out += EXTRA.get(a["slug"], [])
    lang = ' lang="es"' if es else ""
    return " · ".join('<a href="%s"%s>%s</a>' % (h, lang if "privacidad" in t or "Términos" in t else "", esc(t))
                      for t, h in out)


def card(a):
    slug, live = a["slug"], a.get("live")
    lang = ' lang="%s"' % a["lang"] if a.get("lang") else ""
    strip = "".join('<img src="testers/img/%s/%s" alt="" width="%d" height="%d" loading="lazy">' % (slug, f, w, h)
                    for f, w, h in shots(slug)[:3])
    pill = ('<span class="pill live">Out now</span>' if live else
            '<span class="pill test">Closed testing</span>' if a["ready"] else '<span class="pill soon">Testing opens soon</span>')
    if live:
        cta = ('<a class="btn primary" href="https://play.google.com/store/apps/details?id=%s">Get it on Google Play</a>'
               % a["pkg"])
    elif a["ready"]:
        cta = '<a class="btn" href="testers/#%s">Become a tester</a>' % slug
    else:
        cta = '<a class="btn ghost" href="testers/#%s">See what it does</a>' % slug
    return """    <article class="app" id="{slug}">
      <div class="strip" aria-hidden="true">{strip}</div>
      <div class="body">
        <img class="icon" src="testers/img/{slug}/{icon}" alt="" width="64" height="64" loading="lazy">
        <div class="meta"><h3>{name}</h3><p class="kind">{kind} {pill}</p></div>
        <p class="tag"{lang}>{tag}</p>
        <div class="actions">{cta}</div>
        <p class="links">{links}</p>
      </div>
    </article>""".format(slug=slug, strip=strip, icon=T.icon(slug), name=esc(a["name"]), kind=esc(a["kind"]), pill=pill,
                         lang=lang, tag=esc(a["tag"]), cta=cta, links=links(a))


def page():
    apps = T.APPS
    out = [a for a in apps if a.get("live")]
    testing = [a for a in apps if not a.get("live")]
    hero = "".join('<img src="testers/img/%s/%s" alt="%s on a phone" width="%d" height="%d">'
                   % ((s, ) + (portrait(s)[0], esc(next(a["name"] for a in apps if a["slug"] == s))) + portrait(s)[1:])
                   for s in HERO)
    icons = "".join('<a href="#%s" title="%s"><img src="testers/img/%s/%s" alt="%s" width="44" height="44"></a>'
                    % (a["slug"], esc(a["name"]), a["slug"], T.icon(a["slug"]), esc(a["name"])) for a in apps)
    sec = lambda title, note, xs: ("""  <section class="group">
    <h2>{t}</h2>
    <p class="note">{n}</p>
    <div class="grid">
{c}
    </div>
  </section>""".format(t=title, n=note, c="\n".join(card(a) for a in xs))) if xs else ""
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Useful Llamita</title>
<meta name="description" content="Useful Llamita makes small, useful Android apps and games. Every app, its privacy policy, and how to get in touch.">
<link rel="icon" href="img/llamita-192.png">
<style>
  :root {{ --ink:#172b45; --muted:#56657a; --page:#f3f6fb; --card:#fff; --line:#e1e8f1; --navy:#0f2347; --navy2:#1f3f7a;
          --mint:#34d6b4; --mint-ink:#0b5c4c; --amber:#ffd36b; --amber-ink:#6b4a00; --link:#1f4fa3; --shadow:0 8px 24px rgba(15,35,71,.10); }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --ink:#e7eef7; --muted:#a8b6c8; --page:#0b1424; --card:#142238; --line:#243552; --link:#9ec3ff;
            --mint-ink:#7ff0d6; --amber-ink:#ffd36b; --shadow:0 8px 24px rgba(0,0,0,.35); }}
  }}
  * {{ box-sizing:border-box; }}
  html {{ scroll-behavior:smooth; }}
  body {{ overflow-x:hidden; margin:0; background:var(--page); color:var(--ink); font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }}
  a {{ color:var(--link); }}
  .hero {{ position:relative; overflow:hidden; color:#fff; padding:28px 16px 0;
          background:radial-gradient(120% 80% at 85% 0%, #2f63b8 0%, rgba(47,99,184,0) 60%),
                     radial-gradient(90% 70% at 0% 100%, rgba(52,214,180,.35) 0%, rgba(52,214,180,0) 60%),
                     linear-gradient(160deg, var(--navy) 0%, var(--navy2) 100%); }}
  .hero .in {{ max-width:1040px; margin:0 auto; display:grid; grid-template-columns:minmax(0,1fr); gap:20px; }}
  .hero .in > * {{ min-width:0; }}
  .brand {{ display:flex; align-items:center; gap:12px; }}
  .brand img {{ width:56px; height:56px; border-radius:16px; box-shadow:0 4px 14px rgba(0,0,0,.25); }}
  .brand b {{ font-size:22px; letter-spacing:.2px; }}
  .brand span {{ display:block; font-size:13px; opacity:.8; }}
  .hero h1 {{ font-size:clamp(30px,8vw,48px); line-height:1.08; margin:6px 0 10px; letter-spacing:-.5px; }}
  .hero h1 em {{ font-style:normal; color:var(--mint); }}
  .hero p.lead {{ font-size:17px; opacity:.92; margin:0 0 18px; max-width:34em; }}
  .hero .btns {{ display:flex; flex-wrap:wrap; gap:10px; }}
  .btn {{ display:inline-block; padding:11px 18px; border-radius:999px; font-weight:650; text-decoration:none;
          background:var(--navy2); color:#fff; border:2px solid transparent; }}
  .btn.primary {{ background:var(--mint); color:#062c25; }}
  .btn.ghost {{ background:transparent; color:inherit; border-color:currentColor; }}
  .hero .btn.ghost {{ color:#fff; border-color:rgba(255,255,255,.6); }}
  .icons {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }}
  .icons img {{ border-radius:12px; display:block; box-shadow:0 3px 10px rgba(0,0,0,.25); transition:transform .15s; }}
  .icons a:hover img {{ transform:translateY(-3px); }}
  .phones {{ display:flex; justify-content:center; align-items:flex-end; gap:0; height:220px; margin-top:6px; overflow:hidden; }}
  .phones img {{ width:auto; height:190px; border-radius:20px; border:5px solid #0a1630; background:#0a1630;
                box-shadow:0 18px 40px rgba(0,0,0,.45); position:relative; }}
  .phones img:nth-child(1) {{ transform:rotate(-8deg) translate(22px,22px); z-index:1; }}
  .phones img:nth-child(2) {{ height:210px; z-index:2; }}
  .phones img:nth-child(3) {{ transform:rotate(8deg) translate(-22px,22px); z-index:1; }}
  @media (min-width:860px) {{
    .hero {{ padding-top:40px; }}
    .hero .in {{ grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr); align-items:end; }}
    .hero .copy {{ padding-bottom:44px; }}
    .phones {{ height:380px; }}
    .phones img {{ height:330px; }} .phones img:nth-child(2) {{ height:370px; }}
  }}
  main {{ max-width:1040px; margin:0 auto; padding:8px 16px 24px; }}
  .facts {{ display:grid; grid-template-columns:repeat(3,1fr); gap:10px; margin:20px 0 6px; }}
  .facts div {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:12px; text-align:center; }}
  .facts b {{ display:block; font-size:24px; line-height:1.1; }}
  .facts span {{ font-size:13px; color:var(--muted); }}
  .group h2 {{ font-size:24px; margin:28px 0 2px; }}
  .note {{ color:var(--muted); margin:0 0 14px; }}
  .grid {{ display:grid; gap:16px; grid-template-columns:minmax(0,1fr); }}
  .grid > * {{ min-width:0; }}
  @media (min-width:700px) {{ .grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} }}
  @media (min-width:1000px) {{ .grid {{ grid-template-columns:repeat(3,minmax(0,1fr)); }} }}
  .app {{ background:var(--card); border:1px solid var(--line); border-radius:20px; overflow:hidden; box-shadow:var(--shadow);
          display:flex; flex-direction:column; scroll-margin-top:12px; }}
  .strip {{ display:flex; gap:8px; height:170px; padding:14px 14px 0; overflow:hidden;
            background:linear-gradient(180deg, rgba(31,63,122,.14), rgba(52,214,180,.10)); }}
  .strip img {{ height:156px; width:auto; border-radius:10px; flex:none; box-shadow:0 4px 12px rgba(15,35,71,.18); }}
  .body {{ padding:0 16px 16px; display:grid; grid-template-columns:auto 1fr; column-gap:12px; flex:1; align-content:start; }}
  .icon {{ width:64px; height:64px; border-radius:16px; margin-top:-22px; border:3px solid var(--card); background:var(--card);
           box-shadow:0 4px 12px rgba(15,35,71,.2); }}
  .meta h3 {{ margin:8px 0 0; font-size:18px; line-height:1.2; }}
  .kind {{ margin:2px 0 0; font-size:13px; color:var(--muted); display:flex; flex-wrap:wrap; align-items:center; gap:6px; }}
  .pill {{ font-size:12px; font-weight:700; padding:2px 9px; border-radius:999px; white-space:nowrap; }}
  .pill.live {{ background:rgba(52,214,180,.2); color:var(--mint-ink); }}
  .pill.test {{ background:rgba(255,211,107,.28); color:var(--amber-ink); }}
  .pill.soon {{ background:var(--line); color:var(--muted); }}
  .tag, .actions, .links {{ grid-column:1 / -1; }}
  .tag {{ margin:12px 0 12px; }}
  .actions {{ margin-top:auto; }}
  .actions .btn {{ padding:9px 16px; font-size:15px; }}
  .actions .btn.ghost {{ color:var(--link); }}
  .links {{ font-size:14px; margin:12px 0 0; color:var(--muted); }}
  .help {{ margin:32px 0 8px; background:var(--card); border:1px solid var(--line); border-radius:20px; padding:20px;
           display:grid; gap:6px; box-shadow:var(--shadow); }}
  .help h2 {{ margin:0; font-size:22px; }}
  .help p {{ margin:0; }}
  .help .btn {{ justify-self:start; margin-top:8px; }}
  footer {{ text-align:center; color:var(--muted); font-size:14px; padding:18px 16px 36px; }}
</style>
</head>
<body>
<header class="hero">
  <div class="in">
    <div class="copy">
      <div class="brand"><img src="img/llamita-192.png" alt="" width="56" height="56"><div><b>Useful Llamita</b><span>An individual developer in Australia</span></div></div>
      <h1>Small apps that are <em>actually useful.</em></h1>
      <p class="lead">Dash cam, invoices, work hours, language learning, handwriting, health and a few fun games. All made for Android, all on Google Play.</p>
      <div class="btns"><a class="btn primary" href="#apps">See the apps</a><a class="btn ghost" href="#help">Questions?</a></div>
      <nav class="icons" aria-label="Apps">{icons}</nav>
    </div>
    <div class="phones" aria-hidden="true">{hero}</div>
  </div>
</header>
<main id="apps">
  <div class="facts">
    <div><b>{n}</b><span>apps and games</span></div>
    <div><b>{nl}</b><span>out now</span></div>
    <div><b>{nt}</b><span>in testing</span></div>
  </div>
{s1}
{s2}
  <section class="help" id="help">
    <h2>Questions?</h2>
    <p>About an app, a purchase or your data, email <a href="mailto:useful.llamita@gmail.com">useful.llamita@gmail.com</a>. Please say which app you're writing about.</p>
    <p>Each app's privacy policy is linked on its card above.</p>
    <a class="btn" href="testers/">Help test our new apps</a>
  </section>
</main>
<footer>Useful Llamita, an individual developer in Australia · <a href="mailto:useful.llamita@gmail.com">useful.llamita@gmail.com</a></footer>
</body>
</html>
""".format(icons=icons, hero=hero, n=len(apps), nl=len(out), nt=len(testing),
           s1=sec("Out now", "On Google Play for everyone.", out),
           s2=sec("In closed testing", "Nearly ready. Join the test to try them first and help shape them.", testing))


if __name__ == "__main__":
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page())
    print("wrote index.html:", len(T.APPS), "apps")
