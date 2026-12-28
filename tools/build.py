"""Build the IVY site: python tools/build.py  (Python 3.10+, no dependencies)

Japanese copy: content/source.txt (the client's manuscript, converted from Word).
Top page: content/top.html, the approved design B. This script only changes its links and the lines listed in build_top().
The generated pages are committed, so GitHub Pages serves the repository root.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_URL = 'https://ychess-apptix.github.io/ivy-site/'
NOINDEX = True        # set False, with BASE_URL on the real domain, at launch
FORM_ENDPOINT = ''    # URL that accepts the enquiry as a POST; while empty the form is a preview and sends nothing

CO = '株式会社アイビーコーポレーション'
read = lambda p: (ROOT / p).read_text(encoding='utf-8')
e = lambda s: escape(s, quote=False)


# ---------- copy ----------
def parse(text):
    """{'H1/H2/H3/H4': [lines]}; photo placeholders and 'see here' arrows are dropped."""
    out, path = {}, []
    for line in text.splitlines():
        m = re.match(r'(#+) (.*)', line)
        if m:
            n = len(m[1])
            path = path[:n - 1] + [''] * (n - 1 - len(path)) + [m[2]]
            out.setdefault('/'.join(path), [])
        elif line.strip() and not line.startswith(('【写真', '→')):
            out['/'.join(path)].append(line.strip())
    return out


SRC = parse(read('content/source.txt'))


def src(*words):
    """Lines of the first section whose path has every word, in order."""
    for k, v in SRC.items():
        if re.search('.*'.join(map(re.escape, words)), k) and words[-1].split('/')[-1] in k.split('/')[-1]:
            return v
    raise KeyError(words)


ps = lambda lines: ''.join(f'<p>{e(x)}</p>' for x in lines)
ul = lambda lines, cls='': f'<ul class="{cls}">' + ''.join(f'<li>{e(x.removeprefix("- "))}</li>' for x in lines) + '</ul>'
phrases = lambda s: ''.join(f'<span>{e(x)}</span>' for x in re.findall(r'[^、]+、?', s))   # headings break only after a comma
table = lambda lines: [tuple(x[2:].split(' | ', 1)) for x in lines if x.startswith('| ') and not x.startswith('| 項目')]
tbc = lambda s: f'<span class="tbc">{s}</span>'

# ---------- pages ----------
SV = {
    'data': dict(path='service/data/', doc='情報処理サービス事業', name='情報処理サービス', eng='Information Processing', side='in', hero='b3', photo=('n2', 'オフィスで書類を見ながらデータを入力する様子'),
                 price=[('帳票・アンケートのデータ入力', '1件あたり', '数十円〜'), ('名刺のデータ化', '1枚あたり', '数十円〜'), ('顧客データのクレンジング', '1万件あたり', '数万円〜'), ('継続的なBPO(業務受託)', '月額固定制', '数万円〜')],
                 note='データ量が多いほど、1件あたりの単価は抑えられます。'),
    'system': dict(path='service/system/', doc='システム・ソフトウェア開発事業', name='システム・ソフトウェア開発', eng='System & Software Development', side='in', hero='b2', photo=('n1', 'ノートに業務の流れを書きながら打ち合わせる様子'),
                   price=[('Excel業務の自動化ツール、小規模なWebシステム', '', '数十万円〜'), ('業務システム', '販売管理・顧客管理など', '数百万円〜'), ('基幹システムの構築・リプレイス', '複数部門にまたがるもの', '1,000万円以上'), ('保守・運用', '月額', '数万円〜')],
                   note='まず最小限の機能で始めて、段階的に拡張する進め方もご提案できます。'),
    'print': dict(path='service/print/', doc='印刷事業', name='印刷', eng='Printing', side='out', hero='b4', photo=('n3', '刷り上がりをルーペで確かめる様子'),
                  price=[('A4チラシ(片面カラー)', '1,000部、印刷のみ', '数千円〜1万円台'), ('A4チラシ(片面カラー)', '1,000部、デザイン込み', '3万円〜'), ('名刺', '100枚', '数千円〜'), ('会社案内(A4・8ページ)', '1,000部、企画・デザイン・印刷', '20万円〜50万円程度')],
                  note='紙や加工の選び方で費用は変わります。ご予算の範囲で、最も効果的な仕様をご提案します。'),
    'ad': dict(path='service/advertising/', doc='広告代理事業', name='広告代理', eng='Advertising Agency', side='out', hero='b5', photo=('n4', '店先に看板を出す店主と、足を止める通行人'),
               price=[('リスティング広告・SNS広告の運用代行', '最低月額は数万円〜', '広告費の20%程度'), ('バナー制作', '1点', '数千円〜数万円'), ('ランディングページの企画制作', '', '20万円〜50万円程度'), ('折込チラシの折込料', '印刷費に加えて1枚あたり', '数円')],
               note='媒体に支払う広告費は別途かかります。少額から始め、効果を見ながら調整する運用をお勧めしています。'),
}
PAGES = {'': 'ホーム', 'company/': '企業情報', 'company/message/': 'トップメッセージ', 'company/overview/': '会社概要', 'service/': 'サービス',
         **{v['path']: v['name'] for v in SV.values()}, 'solutions/': '連携の例', 'recruit/': '採用情報', 'news/': 'お知らせ',
         'contact/': 'お問い合わせ', 'contact/thanks/': '送信完了', 'privacy/': 'プライバシーポリシー', 'security/': '情報セキュリティ方針'}
NAV = ['company/', 'service/', 'solutions/', 'recruit/', 'news/']
TOP = read('content/top.html')
SPRITE = re.search(r'<svg width="0".*?</svg>', TOP, re.S)[0]
LOGO = f'<svg class="logo" viewBox="0 0 552 128" role="img" aria-label="{CO}"><use href="#lk"/></svg>'

root = lambda path: '/' + BASE_URL.split('/', 3)[3] if path == '404' else '../' * path.count('/') or './'


def trail(path):
    parts = path.split('/')[:-1]
    return [''] + ['/'.join(parts[:i + 1]) + '/' for i in range(len(parts))]


def head(path, title, desc, faq=()):
    r, url = root(path), BASE_URL + ('' if path == '404' else path)
    full = f'{CO} | IT・印刷・広告を一つの窓口で' if path == '' else f'{title} | {CO}'
    desc = desc if len(desc) <= 120 else desc[:119] + '…'
    ld = [{'@context': 'https://schema.org', '@type': 'Organization', 'name': CO, 'url': BASE_URL, 'logo': BASE_URL + 'assets/icon-512.png', 'foundingDate': '2009-02-23',
           'address': {'@type': 'PostalAddress', 'postalCode': '104-0061', 'addressRegion': '東京都', 'addressLocality': '中央区', 'streetAddress': '銀座一丁目12番4号 N&E BLD 7階', 'addressCountry': 'JP'}}]
    if path not in ('', '404'):
        ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': PAGES[c], 'item': BASE_URL + c} for i, c in enumerate(trail(path))]})
    if faq:
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})
    ld = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{escape(desc)}">
{'<meta name="robots" content="noindex,nofollow">' if NOINDEX else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="website"><meta property="og:locale" content="ja_JP"><meta property="og:title" content="{escape(full)}"><meta property="og:description" content="{escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE_URL}assets/ogp.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0c1a33">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{r}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&family=Noto+Sans+JP:wght@400;500;700&display=swap">
<link rel="stylesheet" href="{r}assets/site.css">
<script type="application/ld+json">{ld}</script>
</head>
'''


def header(path):
    r = root(path)
    cur = lambda p: ' aria-current="page"' if p == path else ' aria-current="true"' if path.startswith(p) else ''
    links = ''.join(f'<a href="{r}{p}"{cur(p)}>{PAGES[p]}</a>' for p in NAV)
    return f'''<a class="skip" href="#main">本文へ移動</a>
{SPRITE}
<header id="hd"><a href="{r}">{LOGO}</a>
<button type="button" data-menu aria-controls="nav" aria-expanded="false"><span>メニュー</span></button>
<nav id="nav" aria-label="メイン">{links}<a class="btn" href="{r}contact/">お問い合わせ</a></nav></header>
'''


def footer(path, scripts=''):
    r = root(path)
    col = lambda *k: '<ul>' + ''.join(f'<li><a href="{r}{p}">{PAGES[p]}</a></li>' for p in k) + '</ul>'
    return f'''<footer class="foot"><div>{LOGO}<p>〒104-0061 東京都中央区銀座一丁目12番4号 <span class="nb">N&amp;E BLD 7階</span></p></div><nav aria-label="フッター">{col('company/', 'company/message/', 'company/overview/', 'recruit/')}{col('service/', *[v['path'] for v in SV.values()], 'solutions/')}{col('news/', 'contact/', 'privacy/', 'security/')}</nav><small>写真はイメージです。© {CO}</small></footer>
<script src="{r}assets/site.js" defer></script>{scripts}
</body></html>
'''


def end(path, h='<span>窓口は、</span><br><span>一つだけです。</span>', q=''):
    r = root(path)
    return f'''<section class="end low" id="contact"><img src="{r}assets/img/b6.webp" alt="" width="1536" height="1024" loading="lazy"><div><h2>{h}</h2><p>サービスに関するご相談・お見積りのご依頼など、お気軽にお問い合わせください。原則2営業日以内にご返信します。</p><a class="btn" href="{r}contact/{q}">お問い合わせ</a></div></section>
'''


def write(path, title, desc, body, lead='', eng='', hero=None, cls='', band=True, q='', faq=()):
    r = root(path)
    crumbs = '' if path == '404' else '<nav class="crumbs" aria-label="現在の位置"><ol>' + ''.join(f'<li><a href="{r}{c}">{PAGES[c]}</a></li>' if c != path else f'<li><span aria-current="page">{PAGES[c]}</span></li>' for c in trail(path)) + '</ol></nav>'
    img = f'<img src="{r}assets/img/{hero}.webp" alt="" width="1536" height="1024" fetchpriority="high">' if hero else ''
    html = head(path, title, desc, faq) + f'<body class="sub {cls}">\n' + header(path) + f'''<main id="main">
<section class="ph{'' if hero else ' plain'}">{img}<div class="wrap">{crumbs}<h1>{e(title)}</h1>{f'<p class="eng" lang="en">{e(eng)}</p>' if eng else ''}{f'<p class="lead">{e(lead)}</p>' if lead else ''}</div></section>
{body}{end(path, q=q) if band else ''}</main>
''' + footer(path)
    f = ROOT / ('404.html' if path == '404' else path + 'index.html')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(html, encoding='utf-8', newline='\n')


side = lambda h, body, cls='', at='': f'<section class="band {cls}"{at}><div class="wrap two"><div><h2>{h}</h2></div><div class="txt">{body}</div></div></section>\n'
full = lambda h, body, cls='', at='', intro='': f'<section class="band {cls}"{at}><div class="wrap"><h2>{h}</h2>{intro}{body}</div></section>\n'
dl = lambda rows: '<dl class="tbl">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + '</dl>'
photo = lambda r, p: f'<figure class="shot"><img src="{r}assets/img/{p[0]}.webp" alt="{p[1]}" width="1536" height="1024" loading="lazy"></figure>'
details = lambda qa: ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in qa)
TAX = f'<p class="fine">金額は目安です。{tbc("税込・税別の表記は確認中")}</p>'


def bridge(r):
    """The four divisions on one line, through the single contact point."""
    li = lambda k: f'<li class="{SV[k]["side"]}"><a href="{r}{SV[k]["path"]}"><strong>{SV[k]["name"]}</strong><span>{e(src("サービス一覧", SV[k]["doc"])[0])}</span></a></li>'
    return f'<div class="bridge"><div class="in"><p class="cap"><b>企業の「中」を強くする</b></p><ul>{li("data")}{li("system")}</ul></div><p class="hub"><svg viewBox="0 0 128 128" aria-hidden="true"><g fill="#14284b"><rect width="60" height="60" rx="6"/><rect y="68" width="60" height="60" rx="6"/><rect x="68" y="68" width="60" height="60" rx="6"/></g><path d="M68 60Q68 0 128 0Q128 60 68 60Z" fill="#2f7d4f"/></svg><b>一つの窓口</b></p><div class="out"><p class="cap"><b>「外」への発信を支える</b></p><ul>{li("print")}{li("ad")}</ul></div></div>'


# ---------- top ----------
def build_top():
    t = re.search(r'<main id="main">.*</main>', TOP, re.S)[0]
    rep = [  # (approved design, live page)
        ('<p>代表取締役 竹間 悟</p>', '<p>代表取締役</p><p><a class="more" href="company/message/">トップメッセージを読む</a></p>'),
        ('<p>お知らせは準備中です。</p>', '<p>お知らせは準備中です。</p><a class="more" href="news/">お知らせ一覧</a>'),
        ('<a class="more" href="#contact">採用について問い合わせる</a>', '<a class="more" href="recruit/">採用情報を見る</a>'),
        ('お気軽にお問い合わせください。</p><a class="btn" href="#contact">', 'お気軽にお問い合わせください。</p><a class="btn" href="contact/">'),
        ('<p>内容により異なります。サービスごとの目安は上に記載しています。</p>', '<p>内容により異なります。目安は、各サービスのページに記載しています。</p>'),
        ('<span>すべて、一つの窓口で</span><br><span>ご依頼いただけます</span></h3>', '<span>すべて、一つの窓口で</span><br><span>ご依頼いただけます</span></h3><p><a class="more" href="solutions/">連携の例を見る</a></p>'),
    ]
    for h, k in (('情報処理サービス', 'data'), ('システム・ソフトウェア開発', 'system'), ('印刷', 'print'), ('広告代理', 'ad')):
        rep.append((f'<article><h3>{h}</h3>', f'<article><h3><a href="{SV[k]["path"]}">{h}</a></h3>'))
    for a, b in rep:
        assert t.count(a) == 1, (t.count(a), a)
        t = t.replace(a, b)
    t = re.sub(r'img/(b\d)\.jpg', r'assets/img/\1.webp', t)
    for k in SV:
        a = f'href="{SV[k]["path"]}">'
        i = t.index('</article>', t.index(a))
        t = t[:i] + f'<a class="more" href="{SV[k]["path"]}" aria-label="{SV[k]["name"]}を詳しく見る">詳しく見る</a>' + t[i:]
    html = head('', '', src('トップページ', 'キャッチコピー')[1]) + '<body>\n' + header('') + t + '\n' + footer('', '<script type="module" src="assets/top.js"></script>')
    (ROOT / 'index.html').write_text(html, encoding='utf-8', newline='\n')


# ---------- service detail ----------
def qa_of(k):
    return [re.match(r'Q\. (.*?) ?A\. (.*)', x).groups() for x in src('サービスカテゴリ/' + SV[k]['doc'] + '/Q&A')]


def works_of(k):
    return [re.match(r'\d+\. (\S+(?: \S+)*?) (.*)', x).groups() for x in src('サービスカテゴリ/' + SV[k]['doc'] + '/Project Work')]


def build_service(k):
    v = SV[k]
    path, r, pre = v['path'], root(v['path']), 'サービスカテゴリ/' + v['doc'] + '/'
    sub = [(key.split('/')[-1], val) for key, val in SRC.items() if key.startswith(pre + 'Our Policy/')]
    (pol_h, pol), (con_h, con) = sub[0], sub[1]
    concept = re.search('「(.*)」', con_h)[1]
    if k == 'data':   # three promises: "Nつ目は「…」です。 text"
        pts = [re.match(r'\dつ目は「(.*?)」です。\s*(.*)', x).groups() for x in con[1:]]
        con_b = f'<p>{e(con[0])}</p><ol class="pts">' + ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in pts) + '</ol>'
    else:
        con_b = ps(con)
    menu, groups = src(pre + 'Member / Menu', 'サービスメニュー'), []
    for x in menu:
        if x.startswith('** '):
            groups.append((x[3:], []))
        else:
            groups[-1][1].append(x)
    team = src(pre + 'Member / Menu', 'Members')
    bio = dict(re.match(r'- (\S+?)\((?:.*?)\):(.*)', x).groups() for x in team[1:])
    voice = ''
    for key, val in SRC.items():
        if key.startswith(pre + 'Expert Voice') and key.count('/') == 3 + v['doc'].count('/'):
            q, who = re.match(r'(「.*」) (.*)', key.split('/')[-1]).groups()
            voice += f'<article><h3>{e(q)}</h3>{ps(val)}<p class="who"><b>{e(who)}</b><br>{e(bio[who.split()[-1]])}</p></article>'
    steps = ''.join('<li><b>{}</b><div><h3>{}</h3><p>{}</p></div></li>'.format(int(m[1]), e(m[2]), e(m[3])) for m in (re.match(r'Step (\d+) (\S+) (.*)', x) for x in src(pre + 'Service Flow')))
    faq = qa_of(k)
    jump = [('policy', '方針')]
    body = f'<section class="band" id="policy"><div class="wrap pol"><div><h2>{phrases(pol_h)}</h2>{ps(pol)}</div>{photo(r, v["photo"])}</div></section>\n'
    body += side(e(concept), con_b, 'tone')
    for h, val in sub[2:]:
        worry = 'お悩み' in h
        jump.append(('fit', 'お悩み' if worry else h))
        body += side(e(h), ul([x for x in val if x.startswith('- ')], 'chk' if worry else 'cols') + ps([x for x in val if not x.startswith('- ')]), '', ' id="fit"')
    jump += [('menu', 'メニュー'), ('works', '実績'), ('flow', '流れ'), ('price', '費用'), ('faq', 'ご質問'), ('voice', '担当者')]
    body += full('サービスメニュー', '<div class="menu">' + ''.join(f'<div><h3>{e(h)}</h3>{ul(x)}</div>' for h, x in groups) + '</div>', 'mist', ' id="menu"')
    body += side('実績', '<ul class="works">' + ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in works_of(k)) + '</ul>', '', ' id="works"')
    body += side('ご利用の流れ', f'<ol class="steps">{steps}</ol>', 'mist', ' id="flow"')
    body += full('費用の目安', '<ul class="price">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p><strong>{c}</strong></li>' for a, b, c in v['price']) + f'</ul><p>{v["note"]}</p>{TAX}', '', ' id="price"')
    body += side('よくあるご質問', details(faq), 'line', ' id="faq"')
    body += full('担当者から', f'<div class="voice">{voice}</div>', 'mist', ' id="voice"', f'<p class="intro">{e(team[0])}</p>')
    body += full('あわせて頼めるサービス', '<ul class="others">' + ''.join(f'<li class="{o["side"]}"><a href="{r}{o["path"]}"><strong>{o["name"]}</strong><span>{e(src("サービス一覧", o["doc"])[0])}</span></a></li>' for j, o in SV.items() if j != k) + '</ul>')
    nav = '<nav class="jump" aria-label="ページ内"><div class="wrap">' + ''.join(f'<a href="#{a}">{b}</a>' for a, b in jump) + '</div></nav>\n'
    lead = src('サービス一覧', v['doc'])[0]
    write(path, v['name'], lead, nav + body, lead, v['eng'], v['hero'], v['side'], q=f'?s={k}', faq=faq)


# ---------- everything else ----------
def build_pages():
    # company
    r = '../'
    who, div = src('Who We Are', 'We Create'), src('事業部 Business Division')
    body = side('業務の中身も、伝え方も、変えられる会社です。', ps(who))
    body += full('4つの事業部が、一つの窓口でつながります。', bridge(r), 'mist', '', f'<p class="intro">{e(div[1])}</p>')
    body += side('事業部', '<ul class="works">' + ''.join(f'<li class="{v["side"]}"><h3>{v["doc"]}部</h3><p>{e(src("事業部(企業情報トップ)", v["doc"] + "部")[0])}</p><a class="more" href="{r}{v["path"]}">{v["name"]}を詳しく見る</a></li>' for v in SV.values()) + '</ul>')
    body += '<section class="band line"><div class="wrap pair">' + ''.join(f'<a href="{r}{p}"><strong>{PAGES[p]}</strong><span>{s}</span></a>' for p, s in (('company/message/', 'ごあいさつ、4つの理念、沿革'), ('company/overview/', '所在地、設立、事業内容'))) + '</div></section>\n'
    write('company/', '企業情報', div[0], body, div[0], 'Company', 'b1')

    # message: the representative's name appears only in the company overview
    phil = [re.match(r'\d\. (\S+) (.*)', x).groups() for x in src('私たちの理念')[1:]]
    hist = [m.groups() for m in (re.match(r'(?:- )?(\S+月)\s+(.*)', x) for x in src('沿革')) if m]
    assert len(hist) == 2
    body = side('ご挨拶', ps(src('ご挨拶')) + f'<p class="sign">{CO}<br>代表取締役</p>')
    body += full('私たちの理念', '<ol class="phil">' + ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in phil) + '</ol>', 'mist')
    body += side('沿革', dl([(e(a), e(b)) for a, b in hist]).replace('class="tbl"', 'class="tbl hist"'))
    write('company/message/', 'トップメッセージ', src('ご挨拶')[1], body, '', 'Top Message')

    # overview
    rows = []
    for a, b in table(src('会社概要', '会社概要 Company Overview')):
        b = e(b)
        if a == 'TEL':
            b = tbc('電話番号は確認中')
        if a == '本社所在地':
            b += '<br><a class="more" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&amp;query=%E6%9D%B1%E4%BA%AC%E9%83%BD%E4%B8%AD%E5%A4%AE%E5%8C%BA%E9%8A%80%E5%BA%A7%E4%B8%80%E4%B8%81%E7%9B%AE12%E7%95%AA4%E5%8F%B7">地図を見る(Googleマップ)</a>'
        rows.append((a, b))
    write('company/overview/', '会社概要', f'{CO}の会社概要。2009年設立、東京都中央区銀座。情報処理サービス、システム開発、印刷、広告代理。', side('会社情報', dl(rows)), '', 'Company Overview')

    # service index
    sv = src('サービス一覧', 'サービス Service')
    body = side('企業活動の「中」と「外」を支えます。', ps(sv[1:]))
    body += '<section class="face">'
    for s, h in (('in', '企業の「中」を<wbr>強くする'), ('out', '「外」への発信を<wbr>支える')):
        two = [v for v in SV.values() if v['side'] == s]
        body += f'<div style="--c:{"#1c4b9c" if s == "in" else "#a8461b"}"><h2>{h}</h2>' + ''.join(
            f'<article><img src="{r}assets/img/{v["hero"]}.webp" alt="" width="1536" height="1024" loading="lazy"><h3><a href="{r}{v["path"]}">{v["name"]}</a></h3><p>{e(src("サービス一覧", v["doc"])[0])}</p><dl><dt>{v["price"][0][0]}<br>{v["price"][0][1]}</dt><dd>{v["price"][0][2]}</dd></dl><a class="more" href="{r}{v["path"]}" aria-label="{v["name"]}を詳しく見る">詳しく見る</a></article>' for v in two) + '</div>'
    body += '</section>\n<section class="band"><div class="wrap pair"><a href="../solutions/"><strong>連携の例</strong><span>事業部をまたいでお引き受けした仕事をご紹介します。</span></a><a href="../contact/"><strong>お問い合わせ</strong><span>どのサービスか決まっていなくても、ご相談いただけます。</span></a></div></section>\n'
    write('service/', 'サービス', sv[0], body, sv[0], 'Service', 'b2')

    # solutions: the manuscript's launch example, then every case it marks as shared between divisions
    launch = [('システム開発', '受注管理システムを構築', '注文を受ける仕組みを、発売の前に整えます。', 'in', 'b2', '受注管理の画面'), ('情報処理サービス', '顧客データを整備', '重複をなくし、誰に知らせるかを正しくそろえます。', 'in', 'b3', '顧客データを整える手元'),
              ('印刷', '商品カタログを制作', '企画・デザインから、印刷・納品まで手がけます。', 'out', 'b4', 'カタログを刷る印刷機'), ('広告代理', 'Webとリアルの販促を展開', '画面で見た商品に、街の店先でもう一度出会えます。', 'out', 'b5', '店先のポスターとスマートフォンの広告')]
    body = full('たとえば、新商品を発売するとき', '<ol class="chain">' + ''.join(f'<li class="{s}"><img src="{r}assets/img/{i}.webp" alt="{alt}" width="1536" height="1024" loading="lazy"><p class="by">{a}</p><h3>{b}</h3><p>{c}</p></li>' for a, b, c, s, i, alt in launch) + '</ol>')
    body += side('窓口が一つだと、何が変わるか', f'<p>{e(div[2].split("ことが可能です。", 1)[1])}</p>', 'mist')
    shared = ''
    for k, v in SV.items():
        for a, b in works_of(k):
            m = re.findall(r'[((]([^()()]*?)事業部と連携[))]', b)
            if m or ('折込チラシ' in b and k == 'ad'):
                shared += f'<li><p class="by">{v["name"]} × {"、".join(x.replace("システム開発", "システム・ソフトウェア開発") for x in m) or "印刷"}</p><h3>{e(a)}</h3><p>{e(b)}</p></li>'
    body += side('連携した実績', f'<ul class="works">{shared}</ul>')
    body += f'<section class="wide"><img src="{r}assets/img/n6.webp" alt="同じ写真でそろえたポスター、チラシ、スマートフォンの広告" width="1536" height="1024" loading="lazy"></section>\n'
    write('solutions/', '連携の例', '新商品の発売なら、受注管理システム、顧客データ、カタログ、販促までを一つの窓口で。事業部をまたいだ実績をご紹介します。', body, 'システム、データ、印刷、広告を、一つの窓口でまとめてご依頼いただけます。', 'Solutions', 'b5')

    # recruit
    rec = src('採用情報 Recruit', '私たちと一緒に')
    jobs = ''
    for key, val in SRC.items():
        if '/募集要項/' in key:
            rows = [(a, e(b) + (' ' + tbc('給与の範囲は確認中') if a == '給与・待遇' else '')) for a, b in table(val)]
            jobs += f'<details class="job" open><summary><span>{e(key.split("/")[-1].replace("(正社員)", ""))}<small>正社員</small></span></summary>{dl(rows)}</details>'
    env = [re.match(r'(\S+) (.*)', x).groups() for x in src('働く環境・制度', '一人ひとり')[1:]]
    body = f'<section class="band"><div class="wrap pol"><div><h2>隣の領域にも、自然に触れられる。</h2>{ps(rec)}</div>{photo(r, ("n5", "資料を囲んで話し合う様子"))}</div></section>\n'
    body += side('募集要項', jobs + f'<p class="fine">{tbc("業務内容・勤務地の変更の範囲、休日、試用期間、加入保険は確認中")}</p>', 'mist')
    body += full('働く環境・制度', '<ul class="env">' + ''.join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in env) + '</ul>', '', '', f'<p class="intro">{e(src("働く環境・制度", "一人ひとり")[0])}</p>')
    body += side('エントリー', '<p>お問い合わせフォームで「求人応募」を選んで、ご連絡ください。書類選考の上、面接日程をご案内いたします。</p><p><a class="btn" href="../contact/?type=recruit">応募フォームへ</a></p>', 'mist')
    write('recruit/', '採用情報', '私たちと一緒に、「情報と表現のちから」を磨きませんか。' + rec[1], body, '私たちと一緒に、「情報と表現のちから」を磨きませんか。', 'Recruit', 'b1', band=False)

    # news
    write('news/', 'お知らせ', f'{CO}からのお知らせ。', side('お知らせ一覧', '<p>お知らせは準備中です。</p>'), '', 'News')

    # contact
    f = lambda n, label, typ='text', req=False, ac='', ph='': f'<div class="f"><label for="f-{n}"><span>{label}</span>{"<em>必須</em>" if req else ""}</label><div><input id="f-{n}" name="{n}" type="{typ}"{f" autocomplete={ac}" if ac else ""}{" required" if req else ""} aria-describedby="e-{n}"><p class="err" id="e-{n}"></p></div></div>'
    pv = '' if FORM_ENDPOINT else f'<p class="tbc wide">確認用のフォームです。入力や確認画面はお試しいただけますが、内容は送信されません。</p>'
    form = f'''{pv}<form id="form" novalidate method="post" action="{FORM_ENDPOINT}"{' data-live="1"' if FORM_ENDPOINT else ''}>
<fieldset class="f"><legend><span>お問い合わせ種類</span><em>必須</em></legend><div class="cks"><label class="ck"><input type="radio" name="type" value="ご依頼・ご相談" checked><span>ご依頼・ご相談</span></label><label class="ck"><input type="radio" name="type" value="求人応募"><span>求人応募</span></label></div></fieldset>
{f('name', 'お名前', req=True, ac='name')}{f('company', '会社名', ac='organization')}{f('role', '部署・役職', ac='organization-title')}{f('tel', '電話番号', 'tel', True, 'tel')}{f('email', 'メールアドレス', 'email', True, 'email')}
<fieldset class="f"><legend><span>お問い合わせ種別</span><small>複数選択できます</small></legend><div class="cks">{''.join(f'<label class="ck"><input type="checkbox" name="service" value="{v["name"]}" data-s="{k}"><span>{v["name"]}</span></label>' for k, v in SV.items())}<label class="ck"><input type="checkbox" name="service" value="その他"><span>その他</span></label></div></fieldset>
<div class="f"><label for="f-body"><span>お問い合わせ内容</span></label><div><textarea id="f-body" name="body" rows="7"></textarea></div></div>
<div class="f"><span class="lb">個人情報の取り扱い</span><div><p>{e(src('個人情報の取り扱いについて')[0]).replace('当社のプライバシーポリシー', '当社の<a class="ln" href="../privacy/">プライバシーポリシー</a>')}</p><label class="ck"><input type="checkbox" name="agree" value="1" aria-describedby="e-agree"><span>プライバシーポリシーに同意する</span></label><p class="err" id="e-agree"></p></div></div>
<div class="act"><button class="btn" type="submit">入力内容を確認する</button></div></form>
<div id="review" hidden><h2 tabindex="-1">入力内容の確認</h2><dl class="tbl" id="rv"></dl><p class="err" id="e-send" role="alert"></p><div class="act"><button class="btn ghost" type="button" id="back">修正する</button><button class="btn" type="button" id="send">送信する</button></div></div>
<p class="fine">フォームがご利用いただけない場合のお電話:{tbc('電話番号は確認中')}(受付時間 9:00-18:00)</p>'''
    write('contact/', 'お問い合わせ', 'お見積りのご依頼、サービスについてのご質問、採用へのご応募はこちらから。原則2営業日以内にご返信いたします。', f'<section class="band"><div class="wrap form">{form}</div></section>\n', 'お見積りのご依頼、サービスについてのご質問、採用へのご応募など、お気軽にお問い合わせください。原則2営業日以内にご返信いたします。', 'Contact', band=False)
    done = '<p>お問い合わせいただき、ありがとうございます。担当者より、原則2営業日以内にご返信いたします。</p>' if FORM_ENDPOINT else f'<p class="tbc wide">確認用の画面です。内容は送信されていません。</p><p>公開後は、ここに「お問い合わせいただき、ありがとうございます。担当者より、原則2営業日以内にご返信いたします。」と表示します。</p>'
    write('contact/thanks/', '送信完了', 'お問い合わせの送信が完了しました。', side('ありがとうございます', done + '<p><a class="more" href="../../">ホームへ戻る</a></p>'), '', 'Thank you', band=False)

    # privacy
    P = 'プライバシーポリシー/個人情報保護方針'
    body = ps(src(P)[:1])
    for key, val in SRC.items():
        if key.startswith(P) and key.count('/') == 2:
            body += f'<h2>{e(key.split("/")[-1])}</h2>'
            for x in val:
                if x.startswith('制定日'):
                    body += f'<p class="sign">{e(x)}</p>'
                    continue
                h = f'<li>{e(x[2:])}</li>' if x.startswith('- ') else f'<p>{e(x)}</p>'.replace('お電話(00-0000-0000/受付時間 9:00-18:00)', f'お電話({tbc("電話番号は確認中")}、受付時間 9:00-18:00)')
                body += h
    body = re.sub(r'(?:<li>.*?</li>)+', lambda m: f'<ul class="dot">{m[0]}</ul>', body)
    write('privacy/', 'プライバシーポリシー', f'{CO}の個人情報保護方針。', f'<section class="band"><div class="wrap long">{body}</div></section>\n', '', 'Privacy Policy', band=False)

    # security: only measures the manuscript already promises; the client still has to approve publishing it
    items = [('正確な作業', '入力ルールの標準化、二重チェック(ベリファイ)、論理チェックの自動化を組み合わせ、業務ごとに精度の基準を定めて作業します。'), ('作業環境の管理', '作業環境の入退室を管理し、アクセス制限された環境で作業します。'), ('アクセス権限の最小化', 'データに触れられる人を、業務に必要な範囲に限ります。'),
             ('データの暗号化', 'お預かりするデータは、暗号化して授受します。'), ('機密保持契約', '業務の開始にあたり、機密保持契約(NDA)を締結し、データの授受方法を取り決めます。'), ('作業者への教育', '作業者に、守秘義務と情報の取り扱いに関する教育を行います。'), ('委託先の管理', '業務を委託する場合は、委託先に対して適切な管理を義務付けます。'), ('お客様の基準への対応', 'お客様のセキュリティ基準に合わせた運用にも対応します。')]
    body = f'<p class="tbc wide">原稿の記載をもとにした案です。公開には{CO}様の承認が必要です。</p><p>当社は、お客様からお預かりする情報を守るため、次の対策を行います。</p>' + ''.join(f'<h2>{i}. {a}</h2><p>{b}</p>' for i, (a, b) in enumerate(items, 1)) + '<p><a class="more" href="../privacy/">プライバシーポリシー</a></p>'
    write('security/', '情報セキュリティ方針', 'お預かりする情報を守るための対策をご説明します。', f'<section class="band"><div class="wrap long">{body}</div></section>\n', '', 'Information Security Policy', band=False)

    write('404', 'ページが見つかりません', 'お探しのページが見つかりません。', side('お探しのページは、移動または削除された可能性があります。', f'<p><a class="more" href="{root("404")}">ホームへ戻る</a></p><p><a class="more" href="{root("404")}service/">サービスを見る</a></p>'), '', '404', band=False)


def main():
    css = re.search(r'<style>\n(.*?)</style>', TOP, re.S)[1]
    (ROOT / 'assets/site.css').write_text('/* Generated by tools/build.py from content/base.css, top.html and pages.css */\n' + read('content/base.css') + css + read('content/pages.css'), encoding='utf-8', newline='\n')
    build_top()
    for k in SV:
        build_service(k)
    build_pages()
    urls = [p for p in PAGES if p != 'contact/thanks/']
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{BASE_URL}{p}</loc></url>\n' for p in urls) + '</urlset>\n', encoding='utf-8', newline='\n')
    (ROOT / 'robots.txt').write_text('User-agent: *\n' + ('Disallow: /\n' if NOINDEX else f'Allow: /\nSitemap: {BASE_URL}sitemap.xml\n'), encoding='utf-8', newline='\n')
    print(len(PAGES) + 1, 'pages built')


main()
