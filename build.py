#!/usr/bin/env python3
"""Generate static GitHub Pages HTML from editable JSON (stdlib only)."""
from pathlib import Path
from collections import defaultdict
import json,html,re
ROOT=Path(__file__).resolve().parent
def read(n):return json.loads((ROOT/'data'/f'{n}.json').read_text(encoding='utf-8'))
def esc(x):return html.escape(str(x),quote=True)
lab=read('lab');members=read('members');pub=read('publications')['categories']
NAV=[('Home',''),('Members','members/'),('Research','research/'),('Projects','projects/'),('Publications','publications/'),('News','news/'),('Contact','contact/')]
SUB={'research/':[('Research interests','research/#h.qa0lb0l545z5'),('Research Demos','research/#h.lmgvsvcl4243')],'projects/':[('R&D Projects','projects/#h.u7ob22p10h5c'),('Non-R&D Projects','projects/#h.lsf0q498gxd4')],'members/':[('Professor','members/professors/'),('Members & Alumni','members/members/'),('Recruitment','recruitment/')],'publications/':[('All publications','publications/'),('Journals','publications/journals/'),('Conferences','publications/conferences/'),('Books','publications/books/'),('Patents','publications/patents/')],'news/':[('News & activities','news/'),('Gallery','gallery/'),('Lectures','lectures/')],'contact/':[('Contact','contact/'),('Recruitment','recruitment/')]}
def link(p):return '@/'+p
def button(label,p):return f'<a class="button" href="{link(p)}">{esc(label)}</a>'
def navigation(route):
 out=[]
 for n,p in NAV:
  current=(p==route or (p and route.startswith(p)) or (p=='news/' and route in ('gallery/','lectures/')) or (p=='contact/' and route=='recruitment/'))
  sub=SUB.get(p)
  out.append(f'<div class="nav-item"><a href="{link(p)}" class="nav-link{" current" if current else ""}"'+(' aria-current="page"' if p==route else '')+f'>{n}</a>'+ (f'<button class="sub-toggle" aria-label="{n} 하위 메뉴" aria-expanded="false">⌄</button><div class="nav-drop">'+''.join(f'<a href="{link(t)}">{esc(a)}</a>' for a,t in sub)+'</div>' if sub else '')+'</div>')
 return ''.join(out)
def foot():
 return f'''<footer><div class="wrap foot-grid"><div><img src="@/{lab['logo']}" alt="국립창원대학교 지능형 실감미디어 연구실" class="footer-logo"><p>Intelligent &amp; Immersive Media Lab · Changwon National University</p><p>교수 연구실: 국제교류원(사림아너스) 203호<br>학생 연구실: 4호관(EON관) 201호·202호</p><a href="mailto:sjyu@changwon.ac.kr">sjyu@changwon.ac.kr</a> · <a href="tel:+82552133098">055-213-3098</a></div><div class="foot-links">{''.join(f'<a href="{link(p)}">{n}</a>' for n,p in NAV)}<a href="@/lectures/">Lectures</a><a href="@/gallery/">Gallery</a><a href="@/recruitment/">Recruitment</a></div></div><div class="wrap copyright">© 2020 Intelligent &amp; Immersive Media Lab, Changwon National University.</div></footer>'''
def layout(title,route,body,home=False,desc=None):
  prefix='../'*len(route.strip('/').split('/')) if route else './'
  desc=desc or f'{title} | 국립창원대학교 지능형 실감미디어 연구실'
  markup=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | IMLab · 국립창원대학교</title><meta name="description" content="{esc(desc)}"><meta property="og:title" content="{esc(title)} | IMLab"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="https://cwnuimlab.github.io/{lab['hero']}"><meta property="og:url" content="https://cwnuimlab.github.io/{route}"><link rel="canonical" href="https://cwnuimlab.github.io/{route}"><link rel="icon" href="@/favicon.ico"><link rel="stylesheet" href="@/assets/css/style.css"><script defer src="@/assets/js/main.js"></script></head><body class="{'home' if home else 'inner'}"><a href="#main" class="skip">본문 바로가기</a><header class="site-header"><div class="wrap header-inner"><a href="@/" class="brand"><img src="@/{lab['favicon']}" alt="IMLab 로고"><div><span>Intelligent &amp; Immersive Media Lab</span><small>국립창원대학교 지능형 실감미디어 연구실</small></div></a><button class="menu-toggle" aria-expanded="false" aria-label="메뉴 열기"><span></span><span></span><span></span></button><nav class="main-nav" aria-label="주 메뉴">{navigation(route)}</nav></div></header><main id="main">{body}</main>{foot()}<dialog class="photo-dialog"><button class="dialog-close" aria-label="이미지 닫기">×</button><img alt=""><p></p></dialog></body></html>'''
  return markup.replace('@/',prefix).replace('○ sjyu@changwon.ac.kr / 055-213-3098','○ <a href="mailto:sjyu@changwon.ac.kr">sjyu@changwon.ac.kr</a> / <a href="tel:+82552133098">055-213-3098</a>')
def page_head(title,subtitle='',crumbs=None):
 return f'<div class="page-head"><div class="wrap"><div class="breadcrumbs"><a href="@/">Home</a> <span>/</span> {esc(title)}</div><h1>{esc(title)}</h1>'+ (f'<p>{esc(subtitle)}</p>' if subtitle else '')+'</div></div>'
def sec(s,classes=''):
 cols=s['columns'];n=len(cols)
 if not n:return ''
 grid=f'columns cols-{min(n,4)}'
 # profile images and textual biography should use a narrow first column.
 if classes=='profile':grid+=' profile-grid'
 return f'<section class="source-section {classes}" id="{esc(s["id"])}"><div class="{grid}">'+''.join(f'<div class="source-col">{c["html"]}</div>' for c in cols)+'</div></section>'
def tabs(items,route):
 return '<nav class="subnav" aria-label="이 페이지 메뉴">'+''.join(f'<a href="@/{p}" '+('aria-current="page"' if route==p else '')+f'>{esc(n)}</a>' for n,p in items)+'</nav>'
def anchor_menu(section):
 links=re.findall(r'<a[^>]*href="(#[^"]+)"[^>]*>(.*?)</a>', ''.join(c['html'] for c in section['columns']),flags=re.S)
 if not links:return ''
 return '<nav class="section-nav" aria-label="페이지 내 이동">'+''.join(f'<a href="{esc(href)}">{label.strip("[]")}</a>' for href,label in links)+'</nav>'
def generic(data,title,route,subtitle='',classes='',start=1,header=''):
 sections=data['sections'][start:]
 jump=anchor_menu(sections[0]) if sections else ''
 if jump:sections=sections[1:]
 return page_head(title,subtitle)+'<div class="wrap page-body">'+header+jump+''.join(sec(s,classes) for s in sections)+'</div>' 
def out(route,title,body,home=False):
 p=ROOT/route/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(layout(title,route,body,home),encoding='utf-8');routes.append(route)
routes=[]
hs=lab['sections']
# Home: content preserved; use original source banner and three research images.
intro=hs[1]['columns'];intro_text=next((c['html'] for c in intro if '<h2' in c['html']),intro[-1]['html'])
hero=f'''<section class="hero" style="background-image:url('@/{lab['hero']}')"><div class="wrap hero-inner"><div class="hero-copy"><p class="hero-university">CHANGWON NATIONAL UNIVERSITY</p><h1>지능형 실감미디어<br>연구실</h1><p class="hero-english">Intelligent &amp; Immersive Media Lab.</p><p class="hero-description">인공지능과 컴퓨터비전으로 현실을 이해하고, XR과 디지털 트윈을 통해 현실과 가상 세계를 연결합니다.</p><div class="actions">{button('연구 분야 보기','research/')}{button('연구실 지원 문의','recruitment/')}</div></div></div></section>'''
intro_sec=f'<section class="wrap intro"><div class="intro-copy">{intro_text}</div><img class="intro-image" src="@/{lab["overview_image"]}" alt="IMLab 연구 소개" width="1280" height="761"></section>'
research_cards='<section class="research-overview"><div class="wrap"><div class="section-title"><h2>Research Overview</h2><a href="@/research/">전체 연구 분야</a></div><div class="research-cards">'+''.join(f'<article class="research-card">{c["html"]}<a class="card-link" href="@/research/#h.qa0lb0l545z5">연구 상세 보기</a></article>' for c in hs[3]['columns'])+'</div><div class="actions research-actions">'+button('프로젝트 보기','projects/')+'</div></div></section>'
recent='<section class="wrap home-recent"><div class="section-title"><h2>Recent Publications</h2><a href="@/publications/">전체 연구실적</a></div>'+''.join(c['html'] for c in hs[5]['columns']).replace('<h2 id="h.a8d0phlg76xi">','<h2 class="sr-only">')+'<div class="actions">'+button('저널 논문','publications/journals/')+button('컨퍼런스 논문','publications/conferences/')+'</div></section>'
# Remove redundant heading if the source heading already displayed with section title
recent=re.sub(r'<h2 class="sr-only">\s*(?:<strong>)?Recent publications(?:</strong>)?\s*</h2>','',recent,flags=re.I)
recent=re.sub(r'<p>(20\d{2}) ○ ([^<]+)<br>',r'<p class="recent-paper"><span class="paper-meta">\1 · \2</span><br>',recent)
g=read('gallery')['sections'];activity=[c for s in g[3:11] for c in s['columns'] if c['image_count'] and 'class="source-img' in c['html']]
home_news='<section class="home-news"><div class="wrap"><div class="section-title"><h2>Lab News &amp; Activities</h2><a href="@/news/">연구실 활동 더 보기</a></div><div class="activity-grid">'+''.join(f'<article>{c["html"]}</article>' for c in sorted(activity,key=lambda c:max([int(y) for y in re.findall(r'\b20\d{2}\b', c['text'])] or [0]),reverse=True)[:4])+'</div></div></section>'
home_contact='<section class="wrap home-contact"><div class="contact-card">'+''.join(c['html'] for c in hs[7]['columns'])+'<div class="actions">'+button('교수 소개','members/professors/')+button('연구원 소개','members/members/')+'</div></div><div class="contact-card recruit-card">'+''.join(c['html'] for c in hs[9]['columns'])+button('모집 안내','recruitment/')+'</div></section>'
out('','Home',hero+intro_sec+research_cards+recent+home_news+home_contact,True)
# members overview and dedicated professor/current-alumni records
prof=members['professor'];people=members['people'];membertabs=SUB['members/']
overview=page_head('Members','연구실 구성원')+'<div class="wrap page-body">'+tabs(membertabs,'members/')+'<div class="member-landing"><article><h2>Professor</h2><p>유선진 (Sunjin Yu)</p><p>Professor, Dept. of AI Engineering, Changwon National University</p>'+button('교수 상세 소개','members/professors/')+'</article><article><h2>Members &amp; Alumni</h2><p>박사과정 · 석박사통합과정 · 석사과정 · 학부연구생 · 졸업생</p>'+button('구성원 보기','members/members/')+'</article></div>'+sec(members['landing']['sections'][1])+'</div>'
out('members/','Members',overview)
out('members/professors/','Professor',generic(prof,'Professor','members/professors/','교수 소개','profile',header=tabs(membertabs,'members/professors/')))
# Collapsible individual publication records, preserve content and headings.
def profile_sec(s):
 cols=s['columns']
 if len(cols)==2 and any(c['image_count'] for c in cols):
  new=[]
  for c in cols:
   c=dict(c)
   if not c['image_count']:
    h=c['html'];m=re.search(r'<p[^>]*>\s*(?:<strong>)?\[Publications\](?:</strong>)?\s*</p>',h)
    if m:h=h[:m.start()]+'<details class="member-pubs"><summary>Publications</summary>'+h[m.end():]+'</details>'
    h=re.sub(r'^\s*<p([^>]*)>\s*<strong>(.*?)</strong>\s*</p>',r'<h3>\2</h3>',h,count=1,flags=re.S)
    c['html']=h
   new.append(c)
  return sec({**s,'columns':new},'profile')
 return sec(s)
out('members/members/','Members & Alumni',page_head('Members & Alumni','연구실 인원, 졸업생 및 학부 연구생')+'<div class="wrap page-body">'+tabs(membertabs,'members/members/')+anchor_menu(people['sections'][1])+''.join(profile_sec(s) for s in people['sections'][2:])+'</div>')
# research overview cards + exact detailed source + demos
rs=read('research')
out('research/','Research',page_head('Research','연구 분야와 연구 데모')+'<div class="wrap page-body">'+anchor_menu(rs['sections'][1])+'<div class="research-cards">'+''.join(f'<article class="research-card">{c["html"]}</article>' for c in hs[3]['columns'])+'</div>'+''.join(sec(s,'demo-grid' if any(c['video_count'] for c in s['columns']) else '') for s in rs['sections'][2:])+'</div>')
# projects original R&D / non-R&D membership; add filter without asserting actual current status
pj=read('projects')
def project_sections(data):
 result=''
 for section in data['sections'][2:]:
  for c in section['columns']:
   content=re.sub(r'<p>○ (20\d{2}[^.]*?\.)\s*',r'<p class="project-entry"><span class="project-period">○ \1</span> ',c['html'])
   result+=f'<section class="source-section project-list">{content}</section>'
 return result
out('projects/','Projects',page_head('Projects','연구개발 및 비연구개발 과제')+'<div class="wrap page-body">'+anchor_menu(pj['sections'][1])+project_sections(pj)+'</div>')
# Publications: single canonical source, grouped by type and descending year.
PT=[('All publications','publications/'),('Journals','publications/journals/'),('Conferences','publications/conferences/'),('Books','publications/books/'),('Patents','publications/patents/')]
def pubslug(k):return re.sub('[^a-z]+','-',k.lower()).strip('-')
def pubs(route,title,categories):
 years=sorted({v['year'] for k in categories for v in pub[k] if v['year']},reverse=True)
 filters='<div class="pub-toolbar"><label for="pub-search">논문·저자 검색</label><input id="pub-search" type="search" placeholder="제목, 저자, 저널, DOI 검색"><label for="pub-year">연도</label><select id="pub-year"><option value="">전체 연도</option>'+''.join(f'<option>{y}</option>' for y in years)+'</select><span id="pub-count" aria-live="polite"></span></div>'
 jump='<nav class="section-nav" aria-label="연구실적 분류">'+''.join(f'<a href="#{pubslug(k)}">{esc(k)}</a>' for k in categories)+'</nav>' if len(categories)>1 else ''
 body=page_head(title,'전체 연도별 연구실적 및 서지정보')+'<div class="wrap page-body">'+tabs(PT,route)+jump+filters
 for k in categories:
  groups=defaultdict(list)
  for v in pub[k]:groups[v['year']].append(v)
  slug=pubslug(k)
  body+=f'<section class="pub-category" id="{slug}"><h2>{esc(k)} <span class="count">{len(pub[k])}</span></h2>'
  for y,items in sorted(groups.items(),reverse=True):
   body+=f'<div class="pub-year"><h3>{esc(y or "연도 미표기")}</h3><div class="pub-list">'+''.join(f'<article class="pub-item" data-year="{esc(v["year"])}">{v["html"]}</article>' for v in items)+'</div></div>'
  body+='</section>'
 return body+'<p class="no-results" hidden>검색 결과가 없습니다.</p></div>'
out('publications/','Publications',pubs('publications/','Publications',list(pub)))
out('publications/journals/','Journals',pubs('publications/journals/','Journals',[k for k in pub if 'Journals' in k or 'Chapters' in k]))
out('publications/conferences/','Conferences',pubs('publications/conferences/','Conferences',[k for k in pub if 'Conferences' in k]))
out('publications/books/','Books',pubs('publications/books/','Books',['Books']))
out('publications/patents/','Patents',pubs('publications/patents/','Patents',[k for k in pub if 'Patents' in k]))
out('lectures/','Lectures',generic(read('lectures'),'Lectures','lectures/','강의 및 교육 활동'))
def gallery_sections(ss):
 return ''.join(sec(s,'gallery-grid' if any(c['image_count'] for c in s['columns']) else '') for s in ss)
out('gallery/','Gallery',page_head('Gallery','연구실 주요 활동, 보유 기자재 및 수상 내용')+'<div class="wrap page-body">'+tabs(SUB['news/'],'gallery/')+anchor_menu(g[1])+gallery_sections(g[2:])+'</div>')
out('news/','News',page_head('News & Activities','연구실 주요 활동과 수상')+'<div class="wrap page-body">'+tabs(SUB['news/'],'news/')+gallery_sections(read('news')['sections'])+gallery_sections(read('awards')['sections'])+'</div>')
out('contact/','Contact',page_head('Contact','연구실 위치 및 연락처')+'<div class="wrap page-body">'+tabs(SUB['contact/'],'contact/')+'<div class="contact-card">'+''.join(c['html'] for c in hs[7]['columns'])+'<p><strong>주소</strong> 경상남도 창원시 의창구 창원대학로 20 (51140)</p><p><strong>Email</strong> <a href="mailto:sjyu@changwon.ac.kr">sjyu@changwon.ac.kr</a></p><p><strong>Tel.</strong> <a href="tel:+82552133098">055-213-3098</a></p>'+'<div class="actions">'+button('교수 소개','members/professors/')+'<a class="button secondary" href="https://www.google.com/maps/search/?api=1&amp;query=Changwon+National+University" target="_blank" rel="noopener noreferrer">캠퍼스 위치 보기</a></div></div>'+sec(hs[9])+button('자세한 모집 안내','recruitment/')+'</div>')
rec=read('recruitment')
out('recruitment/','Recruitment',page_head('Recruitment','학부 연구생·연구 인턴 및 대학원생 모집')+'<div class="wrap page-body">'+''.join(sec(s) for s in rec['home']+rec['detail'])+'</div>')
(ROOT/'404.html').write_text(layout('페이지를 찾을 수 없습니다','',page_head('404','요청한 페이지가 없습니다.')+'<div class="wrap page-body">'+button('홈으로 돌아가기','')+'</div>'),encoding='utf-8')
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://cwnuimlab.github.io/{r}</loc></url>' for r in routes)+'</urlset>',encoding='utf-8')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://cwnuimlab.github.io/sitemap.xml\n')
(ROOT/'.nojekyll').touch()
print(f'Generated {len(routes)} pages.')
