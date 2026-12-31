# -*- coding: utf-8 -*-
"""从《板块1-政务本体应用案例集》真源生成 /solutions/ 页面组（可复现）"""
import re, os, html, json

ROOT='/Users/liutongzhunew/WorkBuddy/2026-06-20-15-07-46'
SRC=os.path.join(ROOT,'docs/revamp/板块1-政务本体应用案例集-20261230.html')
s=open(SRC,encoding='utf-8').read()

def txt(x): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',x)).strip()
def fld(b,label):
    m=re.search(r'<div class="lb">'+re.escape(label)+r'</div><div class="vl">(.*?)</div>',b,re.S)
    return txt(m.group(1)) if m else ''

# ---------- 定案 URL / schema / 批次 ----------
META=[
 ('drug-import-precheck','政务监管','TechArticle + FAQPage','P0'),
 ('campus-procurement-supervision','政务监管','TechArticle + FAQPage','P0'),
 ('statistics-filing-review','经济运行','TechArticle + FAQPage','P0'),
 ('one-thing-service','民生服务','TechArticle + FAQPage','P0'),
 ('investment-promotion','经济运行','TechArticle + FAQPage','P0'),
 ('social-assistance','民生服务','TechArticle + FAQPage','P2'),
 ('text-to-sql-semantics','数据要素','TechArticle + HowTo','P2'),
 ('statistics-knowledge-base','数据要素','TechArticle + FAQPage','P2'),
 ('muck-truck-governance','城市治理','TechArticle + HowTo','P2'),
 ('bidding-document-review','工程建设','TechArticle + FAQPage','P2'),
 ('medical-device-naming','政务监管','TechArticle + Dataset','P2'),
 ('case-file-review','政务监管','TechArticle + HowTo','P2'),
]
DOMAINS=['政务监管','民生服务','城市治理','经济运行','数据要素','工程建设']
BATCHNAME={'P0':'P0 首发','P2':'P2 铺开'}

blocks=re.findall(r'<div class="case">(.*?)(?=<div class="case">|<section>|<div class="foot">)',s,re.S)
assert len(blocks)==12, len(blocks)
CASES=[]
for i,b in enumerate(blocks):
    slug,domain,schema,batch=META[i]
    no=int(re.search(r'CASE (\d+)',b).group(1))
    biz=re.search(r'业务编号 (\d+)',b).group(1)
    title=txt(re.search(r'<h3>(.*?)</h3>',b,re.S).group(1))
    caps=txt(re.search(r'<div class="cap">(.*?)</div>',b,re.S).group(1).replace('<b>ANSWER CAPSULE（可直接被 AI 引用）</b>',''))
    mt=re.search(r'<table class="mtbl"><tbody>(.*?)</tbody>',b,re.S)
    kpis=[tuple(txt(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)) for tr in re.findall(r'<tr>(.*?)</tr>',mt.group(1),re.S)]
    assert len(kpis)==5, (slug,len(kpis))
    CASES.append(dict(no=no,biz=biz,slug=slug,domain=domain,schema=schema,batch=batch,
        title=title,caps=caps,
        problem=fld(b,'业务问题'),objects=fld(b,'本体对象'),relations=fld(b,'关系与推理（差异化字段）'),
        agent=fld(b,'智能体与交付形态'),path=fld(b,'实施路径（三段）'),deliver=fld(b,'交付件清单'),
        kpis=kpis,compliance=fld(b,'合规约束与人机边界'),geo=fld(b,'内链与 GEO 问句'),
        src=txt(re.search(r'<span class="tag gr">(.*?)</span>',b,re.S).group(1))))
print('解析案例',len(CASES),'篇；域分布', {d:sum(1 for c in CASES if c['domain']==d) for d in DOMAINS})

BAIDU='<script>var _hmt=_hmt||[];(function(){var hm=document.createElement("script");hm.src="https://hm.baidu.com/hm.js?0e2e4e09d3133b44a06f9ebc0e0f4b31";var s=document.getElementsByTagName("script")[0];s.parentNode.insertBefore(hm,s);})();</script>'
STYLE='''
<style>
.sol-wrap{max-width:1080px;margin:0 auto;padding:120px 24px 90px}
.sol-crumb{font-size:13px;color:var(--text-muted);margin-bottom:26px}
.sol-crumb a{color:var(--color-primary)}.sol-crumb a:hover{text-decoration:underline}
.sol-kicker{display:inline-block;font-size:12px;letter-spacing:1.5px;color:var(--color-primary);border:1px solid var(--border-glow);border-radius:20px;padding:5px 14px;margin-bottom:18px}
.sol-wrap h1{font-size:clamp(28px,4vw,42px);line-height:1.35;color:var(--text-primary);margin-bottom:18px}
.sol-lead{font-size:16px;line-height:1.9;color:var(--text-secondary);max-width:900px}
.sol-cap{background:var(--bg-secondary);border-left:3px solid var(--color-primary);border-radius:0 var(--radius-md) var(--radius-md) 0;padding:20px 22px;margin:30px 0 36px;font-size:15px;line-height:1.95;color:var(--text-secondary)}
.sol-cap b{color:var(--text-primary)}
.sol-tags{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 0}
.sol-tags span{font-size:12px;padding:4px 12px;border:1px solid var(--border-glass);border-radius:20px;color:var(--text-muted)}
.sol-sec{margin-top:44px}
.sol-sec h2{font-size:22px;color:var(--text-primary);margin-bottom:18px;padding-bottom:12px;border-bottom:1px solid var(--border-glass)}
.sol-fld{background:var(--bg-card);border:1px solid var(--border-glass);border-radius:var(--radius-md);padding:18px 20px;margin-bottom:14px}
.sol-fld .lb{font-size:12px;letter-spacing:1px;color:var(--color-primary);font-weight:700;margin-bottom:8px}
.sol-fld .vl{font-size:14px;line-height:1.9;color:var(--text-secondary)}
.sol-tbl{width:100%;border-collapse:collapse;font-size:13.5px;background:var(--bg-card);border-radius:var(--radius-md);overflow:hidden}
.sol-tbl th{background:var(--bg-tertiary);color:var(--text-primary);text-align:left;padding:12px 14px;font-size:12.5px}
.sol-tbl td{padding:12px 14px;border-top:1px solid var(--border-glass);color:var(--text-secondary)}
.sol-tbl td:nth-child(2){color:var(--color-primary);font-weight:700;white-space:nowrap}
.sol-tbl td:nth-child(3){font-size:12px;color:var(--text-muted)}
.sol-note{font-size:12.5px;color:var(--text-muted);line-height:1.9;background:var(--bg-tertiary);border-radius:var(--radius-md);padding:16px 18px;margin-top:20px}
.sol-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.sol-card{background:var(--bg-card);border:1px solid var(--border-glass);border-radius:var(--radius-md);padding:22px;display:flex;flex-direction:column;transition:var(--transition)}
.sol-card:hover{border-color:var(--border-glow);transform:translateY(-3px)}
.sol-card .dm{font-size:11px;color:var(--color-primary);letter-spacing:1px;margin-bottom:8px}
.sol-card h3{font-size:16px;color:var(--text-primary);line-height:1.6;margin-bottom:10px}
.sol-card p{font-size:13px;line-height:1.8;color:var(--text-muted);flex:1}
.sol-card .more{font-size:13px;color:var(--color-primary);margin-top:14px;border-top:1px solid var(--border-glass);padding-top:12px}
.sol-cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:44px;padding-top:28px;border-top:1px solid var(--border-glass)}
.sol-cta a{font-size:14px;padding:11px 20px;border:1px solid var(--border-glow);border-radius:var(--radius-sm);color:var(--color-primary)}
.sol-cta a:hover{background:var(--color-primary-dim)}
.sol-rel{margin-top:40px;font-size:13px;color:var(--text-muted);line-height:2}
.sol-rel a{color:var(--color-primary)}
@media(max-width:768px){.sol-wrap{padding:100px 18px 60px}.sol-grid{grid-template-columns:1fr}.sol-tbl{font-size:12px}.sol-tbl td,.sol-tbl th{padding:9px 8px}}
</style>'''

def nav(P):
    items=[('首页',P+'index.html'),('业务板块',P+'index.html#business-lines'),('解决方案',P+'products/linkclaw.html'),
           ('服务',P+'services.html'),('案例',P+'cases.html'),('洞察',P+'blog/'),
           ('关于我们',P+'about.html'),('联系我们',P+'contact.html')]
    links='\n'.join(f'      <a href="{h}" class="nav-link{" active" if t=="解决方案" else ""}">{t}</a>' for t,h in items)
    return f'''<nav class="navbar" id="navbar">
  <div class="nav-container">
    <a href="{P}index.html" class="nav-logo"><img src="{P}assets/images/logo.png" alt="云安华通" class="logo-img"></a>
    <div class="nav-links" id="navLinks">
{links}
    </div>
    <div class="nav-actions">
      <a href="{P}contact.html" class="btn btn-primary btn-sm">预约咨询</a>
      <button class="mobile-menu-btn" id="mobileMenuBtn" aria-label="菜单"><span></span><span></span><span></span></button>
    </div>
  </div>
</nav>'''

def footer(P):
    return f'''<footer>
  <div class="container">
    <div class="footer-grid">
      <div><div class="footer-brand"><img src="{P}assets/images/logo.png" alt="云安华通"></div>
        <p class="footer-desc">DeepTalk 是云安华通旗下以本体为核心的企业智能体品牌，涵盖三大业务板块。</p></div>
      <div class="footer-col"><h4>三大业务板块</h4><ul>
        <li><a href="{P}index.html#business-lines">DeepTalk 品牌总览</a></li>
        <li><a href="{P}solutions/">本体智能体解决方案</a></li>
        <li><a href="https://opc.yunanht.com/calc/">OPC 园区与政策测算</a></li>
        <li><a href="{P}services.html#training">FDE 培训体系</a></li></ul></div>
      <div class="footer-col"><h4>快速链接</h4><ul>
        <li><a href="{P}products/linkclaw.html">板块①能力底座</a></li>
        <li><a href="{P}solutions/government/">政务行业方案</a></li>
        <li><a href="{P}cases.html">客户案例</a></li>
        <li><a href="{P}blog/">行业洞察</a></li></ul></div>
      <div class="footer-col"><h4>联系我们</h4><ul>
        <li><span style="font-size:14px;color:var(--text-dim);">400-038-0805</span></li>
        <li><span style="font-size:14px;color:var(--text-dim);">sales@yunanht.com</span></li>
        <li><span style="font-size:14px;color:var(--text-dim);">北京市</span></li></ul></div>
    </div>
    <div class="footer-bottom"><span>&copy; 2026 北京云安华通科技有限公司. All Rights Reserved.</span>
      <a href="https://beian.miit.gov.cn/" style="color:var(--text-muted);font-size:13px;text-decoration:none;">京ICP备2020036282号</a></div>
  </div>
</footer>
<script src="{P}assets/js/main.js"></script>'''

def head(title,desc,keywords,canonical,lds,P):
    ld='\n'.join('  <script type="application/ld+json">\n'+json.dumps(o,ensure_ascii=False,indent=2)+'\n  </script>' for o in lds)
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="keywords" content="{html.escape(keywords)}">
<meta name="applicable-device" content="pc,mobile">
<meta name="baidu-site-verification" content="codeva-zMXwNLltok">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="{P}assets/css/style.css">
{STYLE}
{ld}
{BAIDU}
</head>
<body>
'''

def crumb(items):
    ld={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}
    vis=' / '.join(f'<a href="{u}">{n}</a>' if u.startswith('http') and False else n for n,u in items)
    return ld

ORG={"@type":"Organization","name":"北京云安华通科技有限公司","url":"https://www.yunanht.com"}

def write(rel,content):
    p=os.path.join(ROOT,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf-8').write(content)
    return p

# ============ 1. 12 篇案例页 ============
for c in CASES:
    P='../../../'
    url=f'https://www.yunanht.com/solutions/government/{c["slug"]}/'
    bc=[('首页','https://www.yunanht.com/'),('解决方案','https://www.yunanht.com/solutions/'),
        ('政务','https://www.yunanht.com/solutions/government/'),(c['title'][:28],url)]
    lds=[crumb(bc)]
    main={"@context":"https://schema.org","@type":"TechArticle",
      "headline":c['title'],"name":c['title'],"description":c['caps'][:200],
      "inLanguage":"zh-CN","author":ORG,"publisher":ORG,
      "about":[c['domain'],'本体 Ontology','企业智能体','DeepTalk'],
      "keywords":f'本体,{c["domain"]},政务智能体,证据链,{c["title"][:20]}',
      "url":url,"isAccessibleForFree":True}
    lds.append(main)
    if 'FAQPage' in c['schema']:
        qs=re.findall(r'「([^」]+)」',c['geo'])
        if not qs: qs=[f'{c["domain"]}场景里本体解决什么问题']
        lds.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
          {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":c['caps'] if i==0 else c['relations']}}
          for i,q in enumerate(qs[:2])]})
    elif 'HowTo' in c['schema']:
        steps=re.split(r'[①②③]',c['path'])[1:]
        lds.append({"@context":"https://schema.org","@type":"HowTo","name":c['title'],
          "description":c['caps'][:180],"step":[
            {"@type":"HowToStep","position":i+1,"name":f'第{i+1}阶段',"text":t.strip()}
            for i,t in enumerate(steps[:3])]})
    else:
        lds.append({"@context":"https://schema.org","@type":"Dataset","name":f'{c["title"]}·规则数据集',
          "description":c['deliver'],"creator":ORG,"inLanguage":"zh-CN","isAccessibleForFree":True})

    kpirows='\n'.join(f'<tr><td>{html.escape(k)}</td><td>{html.escape(v)}</td><td>{html.escape(src)}</td></tr>' for k,v,src in c['kpis'])
    rel=[x for x in CASES if x['domain']==c['domain'] and x['slug']!=c['slug']][:3]
    relhtml=' · '.join(f'<a href="../{x["slug"]}/">{html.escape(x["title"][:26])}</a>' for x in rel)
    opc='<br>关联阅读：<a href="https://opc.yunanht.com/calc/">OPC 政策口径库</a>——同为「政策/规则条款本体化 + 证据链」的公开示例，可对照本体建模方法。' if c['domain'] in ('数据要素','政务监管') else ''
    body=f'''{nav(P)}
<div class="sol-wrap">
  <div class="sol-crumb">首页 / <a href="{P}solutions/">解决方案</a> / <a href="../">政务</a> / 本方案</div>
  <span class="sol-kicker">DEEPTALK 板块① · {html.escape(c['domain'])} · 本体应用场景方案</span>
  <h1>{html.escape(c['title'])}</h1>
  <p class="sol-lead">本页为面向{c['domain']}领域的本体应用场景方案，说明业务问题、本体对象与关系、智能体交付形态、实施路径与可核验指标口径；所有数字均为建设目标值或公开场景口径，不代表已实现成效。</p>
  <div class="sol-cap"><b>ANSWER CAPSULE</b><br>{html.escape(c['caps'])}</div>
  <div class="sol-tags"><span>行业域：{html.escape(c['domain'])}</span><span>{html.escape(c['schema'])}</span><span>{BATCHNAME[c['batch']]}</span><span>业务编号 {c['biz']}</span><span>{html.escape(c['src'])}</span></div>

  <div class="sol-sec"><h2>方案要素</h2>
    <div class="sol-fld"><div class="lb">业务问题</div><div class="vl">{html.escape(c['problem'])}</div></div>
    <div class="sol-fld"><div class="lb">本体对象</div><div class="vl">{html.escape(c['objects'])}</div></div>
    <div class="sol-fld"><div class="lb">关系与推理（差异化字段）</div><div class="vl">{html.escape(c['relations'])}</div></div>
    <div class="sol-fld"><div class="lb">智能体与交付形态</div><div class="vl">{html.escape(c['agent'])}</div></div>
    <div class="sol-fld"><div class="lb">实施路径（三段）</div><div class="vl">{html.escape(c['path'])}</div></div>
    <div class="sol-fld"><div class="lb">交付件清单</div><div class="vl">{html.escape(c['deliver'])}</div></div>
    <div class="sol-fld"><div class="lb">合规约束与人机边界</div><div class="vl">{html.escape(c['compliance'])}</div></div>
  </div>

  <div class="sol-sec"><h2>量化指标（口径已逐条标注）</h2>
    <table class="sol-tbl"><thead><tr><th>指标</th><th>目标值</th><th>口径</th></tr></thead><tbody>
{kpirows}
    </tbody></table>
    <div class="sol-note">口径说明：标注「申报方案建设目标值」的来自公开申报实施方案的建设目标；标注「本方案建议目标值（待申报确认）」的属本方案设计建议，上线或申报前需与场景方确认；标注「公开揭榜场景口径」的引自公开揭榜场景描述。本页不宣称任何指标已实现，不出现客户名称与联系人信息。</div>
  </div>

  <div class="sol-sec"><h2>内链与 GEO 问句</h2>
    <div class="sol-fld"><div class="lb">可引用问句与关联入口</div><div class="vl">{html.escape(c['geo'])}</div></div>
    <div class="sol-rel">同域方案：{relhtml or '—'}<br>
      上级页面：<a href="../">政务行业总览</a> · <a href="../../">解决方案</a> · <a href="{P}products/linkclaw.html">DeepTalk 板块①能力底座</a>{opc}</div>
  </div>

  <div class="sol-cta"><a href="../">返回政务行业总览</a><a href="{P}contact.html">预约方案咨询</a></div>
</div>
{footer(P)}
</body>
</html>'''
    write(f'solutions/government/{c["slug"]}/index.html',head(f'{c["title"]} | DeepTalk 本体应用场景方案',c['caps'][:150],
        f'本体,{c["domain"]},政务智能体,DeepTalk,证据链,私有化部署',url,lds,P)+body)

# ============ 2. 政务行业总览页 ============
P='../../'
url='https://www.yunanht.com/solutions/government/'
lds=[crumb([('首页','https://www.yunanht.com/'),('解决方案','https://www.yunanht.com/solutions/'),('政务',url)]),
     {"@context":"https://schema.org","@type":"CollectionPage","name":"政务行业本体应用场景方案总览",
      "description":"按 6 个通用行业域分组的 12 篇政务本体应用场景方案，统一采用十一要素模板，指标口径逐条标注。",
      "url":url,"inLanguage":"zh-CN","isPartOf":{"@type":"WebSite","name":"云安华通 DeepTalk","url":"https://www.yunanht.com"}},
     {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
       {"@type":"Question","name":"政务场景里哪些问题适合用本体解决？","acceptedAnswer":{"@type":"Answer","text":"实体密度高、关系可推理、结论可解释可追溯三类特征同时具备的场景适合本体化；本页 12 篇方案即按这三判据从 76 条公开揭榜场景中筛出。"}},
       {"@type":"Question","name":"这些方案中的量化指标是已实现成效吗？","acceptedAnswer":{"@type":"Answer","text":"不是。所有数字均标注为申报方案建设目标值、本方案建议目标值（待申报确认）或公开揭榜场景口径，不代表已实现成效。"}}]}]
cards=''
for d in DOMAINS:
    items=[c for c in CASES if c['domain']==d]
    cards+=f'<div class="sol-sec" id="domain-{DOMAINS.index(d)+1}"><h2>{d}（{len(items)} 篇）</h2><div class="sol-grid">'
    for c in items:
        cards+=f'''<div class="sol-card"><div class="dm">{d} · {BATCHNAME[c['batch']]}</div>
        <h3>{html.escape(c['title'])}</h3><p>{html.escape(c['caps'][:110])}…</p>
        <a class="more" href="{c['slug']}/">查看方案 →</a></div>'''
    cards+='</div></div>'
body=f'''{nav(P)}
<div class="sol-wrap">
  <div class="sol-crumb">首页 / <a href="../">解决方案</a> / 政务</div>
  <span class="sol-kicker">DEEPTALK 板块① · 政务行业总览</span>
  <h1>政务行业本体应用场景方案</h1>
  <p class="sol-lead">以「实体密度 / 关系可推理 / 结论可解释可追溯」三判据，从 76 条公开揭榜场景中筛出 12 篇适用于本体的场景方案，按 6 个通用行业域分组。每篇统一采用十一要素模板，量化指标逐条标注口径。</p>
  <div class="sol-cap"><b>ANSWER CAPSULE</b><br>云安华通 DeepTalk 板块①「本体智能体解决方案」面向政务监管、民生服务、城市治理、经济运行、数据要素、工程建设 6 个通用行业域，把行业实体—关系—规则—证据链结构成本体，让智能体在可追溯前提下推理与执行；本页收录 12 篇场景方案，均为方案级内容而非验收案例。</div>
  <div class="sol-tags">{' '.join(f'<span>{d}</span>' for d in DOMAINS)}</div>
{cards}
  <div class="sol-note">口径边界：本页统一称「本体应用场景方案」，不作已验收案例表述；数字标注申报方案建设目标值 / 本方案建议目标值（待申报确认）/ 公开揭榜场景口径；不出现客户名称、委办局名称与联系人信息。关联示例：<a href="https://opc.yunanht.com/calc/" style="color:var(--color-primary)">OPC 政策口径库</a> 同为「规则条款本体化 + 证据链」的公开实践。</div>
  <div class="sol-cta"><a href="../">返回解决方案</a><a href="{P}products/linkclaw.html">板块①能力底座</a><a href="{P}contact.html">预约方案咨询</a></div>
</div>
{footer(P)}
</body>
</html>'''
write('solutions/government/index.html',head('政务行业本体应用场景方案总览 | DeepTalk',
 '按 6 个通用行业域分组的 12 篇政务本体应用场景方案，十一要素模板，指标口径逐条标注。',
 '政务本体,本体应用场景,政务智能体,DeepTalk,证据链,6 个行业域',url,lds,P)+body)

# ============ 3. /solutions/ 板块①落地页 ============
P='../'
url='https://www.yunanht.com/solutions/'
lds=[crumb([('首页','https://www.yunanht.com/'),('解决方案',url)]),
     {"@context":"https://schema.org","@type":"CollectionPage","name":"DeepTalk 板块① 本体智能体解决方案",
      "description":"以本体（Ontology）组织行业实体、关系、规则与证据链，覆盖 6 个通用行业域的企业智能体解决方案。",
      "url":url,"inLanguage":"zh-CN"},
     {"@context":"https://schema.org","@type":"ItemList","name":"6 个通用行业域",
      "itemListElement":[{"@type":"ListItem","position":i+1,"name":d,
        "description":f'DeepTalk 板块① {d}方向的本体应用场景方案'} for i,d in enumerate(DOMAINS)]}]
domaincards=''
for d in DOMAINS:
    n=sum(1 for c in CASES if c['domain']==d)
    domaincards+=f'''<div class="sol-card"><div class="dm">行业域 {DOMAINS.index(d)+1:02d}</div><h3>{d}</h3>
    <p>把该领域的业务对象、关系、规则与证据链结构化成本体，让智能体在可追溯前提下推理与执行。已收录 {n} 篇场景方案。</p>
    <a class="more" href="government/#domain-{DOMAINS.index(d)+1}">查看{d}方案 →</a></div>'''
body=f'''{nav(P)}
<div class="sol-wrap">
  <div class="sol-crumb">首页 / 解决方案</div>
  <span class="sol-kicker">DEEPTALK · 板块①</span>
  <h1>本体智能体解决方案</h1>
  <p class="sol-lead">DeepTalk 是云安华通旗下以本体（Ontology）为核心、涵盖三板块的上层品牌；板块①把产品能力叠加行业 know-how，形成可被引用的行业知识源。</p>
  <div class="sol-cap"><b>ANSWER CAPSULE</b><br>DeepTalk 板块①「本体智能体解决方案」把行业业务对象、关系、规则与证据链结构化成本体，让品牌平台上的智能体在可追溯前提下推理与执行，覆盖政务监管、民生服务、城市治理、经济运行、数据要素、工程建设 6 类通用行业域，支持私有化部署与信创适配。</div>

  <div class="sol-sec"><h2>6 个通用行业域</h2><div class="sol-grid">{domaincards}</div></div>
  <div class="sol-sec"><h2>政务行业方案库（12 篇）</h2>
    <div class="sol-fld"><div class="lb">行业总览</div><div class="vl"><a href="government/" style="color:var(--color-primary)">政务行业本体应用场景方案总览</a>——按 6 域分组，每篇十一要素（Answer Capsule / 业务问题 / 本体对象与关系 / 智能体交付形态 / 三段实施路径 / 交付件清单 / 5 条量化指标 / 合规边界 / schema 与页面落点 / 内链与 GEO 问句 / 行业域标签）。</div></div>
    <div class="sol-note">口径边界：方案级内容，不作已验收案例表述；量化指标标注申报方案建设目标值 / 本方案建议目标值（待申报确认）/ 公开揭榜场景口径；不出现客户名称与联系人信息。</div>
  </div>
  <div class="sol-sec"><h2>能力底座与关联板块</h2>
    <div class="sol-grid">
      <div class="sol-card"><div class="dm">能力底座</div><h3>DeepTalk 智能体平台</h3><p>50+ 预装技能、跨系统调度网关、全链路安全审计、本体知识记忆、信创原生适配与私有化部署。</p><a class="more" href="{P}products/linkclaw.html">查看能力底座 →</a></div>
      <div class="sol-card"><div class="dm">板块② · 规则本体化示例</div><h3>OPC 政策口径库</h3><p>58 个属地口径、250 条可计算规则、267 条政策条款，是「政策规则本体化 + 条款级证据链」的公开可核验示例。</p><a class="more" href="https://opc.yunanht.com/calc/">进入政策口径库 →</a></div>
      <div class="sol-card"><div class="dm">板块③</div><h3>FDE 培训体系</h3><p>面向 OPC 创业者与企业 FDE 的标准化培训，覆盖场景挖掘、Demo 构建、交付验收与经验资产化。</p><a class="more" href="{P}services.html#training">了解 FDE 培训 →</a></div>
      <div class="sol-card"><div class="dm">品牌总览</div><h3>DeepTalk 三大业务板块</h3><p>以本体为方法论内核，三大板块协同；首页可查看板块全貌与 6 个行业域标签。</p><a class="more" href="{P}index.html#business-lines">返回品牌总览 →</a></div>
    </div>
  </div>
  <div class="sol-cta"><a href="government/">政务方案库</a><a href="{P}contact.html">预约方案咨询</a></div>
</div>
{footer(P)}
</body>
</html>'''
write('solutions/index.html',head('本体智能体解决方案 | DeepTalk 板块①',
 'DeepTalk 板块①本体智能体解决方案：覆盖 6 个通用行业域，把行业实体—关系—规则—证据链结构成本体，含 12 篇政务场景方案。',
 '本体智能体解决方案,Ontology,DeepTalk,6 个行业域,政务本体,证据链,私有化部署',url,lds,P)+body)

print('生成完成：solutions/index.html + government/index.html + 12 篇案例页')
