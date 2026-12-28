#!/usr/bin/env python3
"""Build the IMLab academic site from the migrated JSON. Python standard library only."""
from pathlib import Path
from collections import defaultdict
import html, json, re, hashlib
ROOT=Path(__file__).resolve().parent
def read(name):return json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf-8'))
def esc(value):return html.escape(str(value),quote=True)
def plain(value):return html.unescape(re.sub(r'<[^>]+>','',value)).strip()
lab=read('lab'); members=read('members'); research=read('research'); projects=read('projects'); publications=read('publications')['categories']; gallery=read('gallery')['sections']; lectures=read('lectures')['sections']; recruitment=read('recruitment')
hs=lab['sections']
research_content=read('research-fields'); professor_awards=read('professor-awards')
ROUTES={
 'home':('Home','',[]),
 'members':('Members','교수 및 연구실 구성원',[('professor','Professor'),('current','Current Members'),('alumni','Alumni'),('undergraduate','Undergraduate')]),
 'research':('Research','핵심 연구 분야와 연구 데모',[('interests','Research Interests'),('spatial-ai','Spatial AI & Computer Vision'),('xr-digital-twins','XR & Digital Twins'),('generative-ai','Generative AI & Interaction'),('demos','Research Demos')]),
 'projects':('Projects','연구개발 및 비연구개발 과제',[('rd','R&D Projects'),('non-rd','Non-R&D Projects')]),
 'publications':('Publications','논문, 학술대회, 저서 및 지식재산권',[('journals','Journals'),('conferences','Conferences'),('books','Books'),('patents','Patents')]),
 'gallery':('Gallery','연구실 활동, 보유 기자재 및 수상',[('activities','Activities'),('equipment','Equipment'),('awards','Awards')]),
 'lectures':('Lectures','강의 및 교육 활동',[('present','Present'),('previous','Previous')]),
 'contact':('Contact','연구실 위치, 연락처 및 연구생 모집',[('location','Location'),('recruitment','Recruitment')])
}
ALIASES={'members/':'members','members/professors/':'members/professor','members/members/':'members/current','research/':'research','projects/':'projects','publications/':'publications','publications/journals/':'publications/journals','publications/conferences/':'publications/conferences','publications/books/':'publications/books','publications/patents/':'publications/patents','news/':'gallery/activities','gallery/':'gallery','lectures/':'lectures','contact/':'contact','recruitment/':'contact/recruitment'}
def url(route,fragment=None):return '#'+route+('/'+fragment if fragment else '')
def link(label,route,kind='button'):
 return f'<a class="{kind}" href="#{esc(route)}">{esc(label)} <span aria-hidden="true">↗</span></a>'
def clean(markup):
 # Google Sites heading IDs and relative paths are replaced by stable new route IDs.
 markup=re.sub(r'\s+id="h\.[^"]+"','',markup)
 markup=re.sub(r'href="@/([^"]*)"',lambda m:'href="#'+ALIASES.get(m[1],m[1].rstrip('/') or 'home')+'"',markup)
 markup=markup.replace('@/assets/','./assets/')
 return markup
def col_html(s):return ''.join(clean(c['html']) for c in s['columns'])
def heading(label,desc='',action=''):
 return f'<div class="section-heading"><div><h2>{esc(label)}</h2>'+ (f'<p>{esc(desc)}</p>' if desc else '')+f'</div>{action}</div>'
def block(route,key,title,body,desc='',class_=''):
 return f'<section class="content-section {class_}" id="{route}-{key}" data-section="{key}">{heading(title,desc)}{body}</section>'
def page(route,blocks):
 name,subtitle,tabs=ROUTES[route]
 nav=''.join(f'<a href="{url(route,k)}" data-subnav="{k}">{esc(label)}</a>' for k,label in tabs if route!="research" or k!="interests")
 return f'''<section class="page-panel" data-page="{route}" id="page-{route}" aria-label="{esc(name)}" hidden>
 <header class="page-head"><div class="wrap"><h1>{esc(name)}</h1><p>{esc(subtitle)}</p></div></header>
 <div class="section-navigation"><nav class="wrap section-nav" aria-label="{esc(name)} sections">{nav}</nav></div>
 <div class="wrap page-content">{blocks}</div></section>'''
def navbar():
 items=[]
 for route,(name,_,subs) in ROUTES.items():
  submenu=''.join(f'<a href="{url(route,key)}">{esc(label)}</a>' for key,label in subs if route!="research" or key!="interests")
  items.append(f'<div class="nav-item"><a class="nav-link" href="#{route}" data-main-nav="{route}">{name}</a>'+ (f'<button class="nav-expand" aria-label="{name} 하위 메뉴" aria-expanded="false">⌄</button><div class="nav-dropdown">{submenu}</div>' if submenu else '')+'</div>')
 return ''.join(items)
def logo(name,alt,cls=''):
 return f'<img class="{cls}" src="./assets/images/logos/{name}" alt="{esc(alt)}">'
def lab_brand():
 return logo('imlab-symbol.png','','lab-symbol')+'<span class="lab-brand-text"><strong>지능형 실감미디어 연구실</strong><small lang="en">Intelligent &amp; Immersive Media Lab.</small></span>'
def footer():
 n=''.join(f'<a href="#{k}">{v[0]}</a>' for k,v in ROUTES.items())
 return f'''<footer class="site-footer"><div class="wrap footer-grid"><div><div class="footer-brand"><a class="footer-lab-brand" href="#home" aria-label="지능형 실감미디어 연구실 홈페이지">{lab_brand()}</a>{logo('university-kor-white.webp','국립창원대학교','footer-university-logo')}</div><p>경상남도 창원시 의창구 창원대학로 20, 4호관(EON관) 201, 202호<br><a href="tel:+82552133098">055-213-3098</a> · <a href="mailto:sjyu@changwon.ac.kr">sjyu@changwon.ac.kr</a></p></div><nav class="footer-nav" aria-label="Footer navigation">{n}</nav></div><div class="wrap copyright">© 2020 Intelligent &amp; Immersive Media Lab, Changwon National University.</div></footer>'''
def media(src,caption,kind='photo'):
 return f'<button class="image-open {kind}" type="button" data-image="{esc(src)}" data-caption="{esc(caption)}" aria-label="{esc(caption or "이미지")} 확대"><img src="{esc(src)}" alt="{esc(caption)}" loading="lazy" decoding="async"></button>'
def photo_info(c):
 h=clean(c['html'])
 m=re.search(r'<img\s+[^>]*src="([^"]+)"[^>]*>',h)
 if not m:return '',plain(h)
 caption=plain(h[:m.start()]+h[m.end():])
 return m[1],caption
def figure(c,tag=''):
 src,caption=photo_info(c)
 if not src:return ''
 return f'<figure class="photo-card">{media(src,caption or "IMLab 연구실 활동")}' + (f'<figcaption>{esc(caption)}</figcaption>' if caption else '')+'</figure>'
topics=[]
for c in hs[3]['columns']:
 src,caption=photo_info(c)
 h=clean(c['html'])
 name=plain(re.search(r'<h2[^>]*>(.*?)</h2>',h,re.S)[1])
 details=plain(re.search(r'<p>(.*?)</p>',h,re.S)[1])
 topics.append((name,details,src))
# Home: image-led introduction and a genuine interactive research showcase.
intro=clean(hs[1]['columns'][0]['html'])
# The homepage derives its latest papers from exactly the same journal records as Publications.
def journal_summary(v):
 citation=re.sub(r'^\[\d+\]\s*','',v['citation'])
 citation=re.split(r'\s+https?://',citation,maxsplit=1)[0]
 matches=list(re.finditer(r'\b((?:19|20)\d{2})\.(\d{1,2})(?:\.(\d{1,2}))?(?!\d)',citation))
 if matches:
  m=matches[-1]; parts=[int(x) if x else 0 for x in m.groups()]
  date='.'.join(f'{x:02d}' if i else str(x) for i,x in enumerate(parts) if x)
 else:
  parts=[int(v['year'] or 0),0,0]; date=v['year']
 accepted=bool(re.search(r'\bAccepted\b',citation,re.I))
 # Explicit structured metadata may be supplied for unusual citation formats.
 split=re.split(r'(?<!\b[A-Z])(?<!\bJr)(?<!\bSr)\.\s+',citation,maxsplit=2)
 authors=v.get('authors',split[0] if len(split)>1 else '')
 title=v.get('title',split[1] if len(split)>2 else citation)
 venue=v.get('venue',split[2].split(',',1)[0].rstrip('.') if len(split)>2 else '')
 return tuple(parts),date,accepted,authors,title,venue
journal_records=publications['International Journals']+publications['Domestic Journals']
recent_records=sorted(journal_records,key=lambda v:journal_summary(v)[0],reverse=True)[:5]
recent_html=''
for v in recent_records:
 date_key,date,accepted,authors,title,venue=journal_summary(v)
 target=v.get('doi_or_url','')
 title_html=f'<a class="paper-title" href="{esc(target)}" target="_blank" rel="noopener noreferrer">{esc(title)} <span aria-hidden="true">↗</span></a>' if target else f'<strong class="paper-title">{esc(title)}</strong>'
 status='<span class="paper-status">Accepted</span>' if accepted else ''
 recent_html+=f'<article class="recent-paper"><div class="paper-source"><strong>{esc(date)}</strong>{status}</div><div>{title_html}<p class="paper-venue">{esc(venue)}</p><p class="paper-authors">{esc(authors)}</p></div></article>'

# Single chronological source for Gallery Activities and the homepage carousel.
def gallery_section(title):
 start=next(i for i,s in enumerate(gallery) if s['heading']==title)+1
 end=next((i for i in range(start,len(gallery)) if gallery[i]['heading']),len(gallery))
 return gallery[start:end]
def gallery_date_key(c,field):
 value=c.get(field,'')
 if not value:
  m=re.search(r'\b20\d{2}\b',c['text']);value=m[0] if m else ''
 return tuple((list(map(int,value.split('-')))+[0,0,0])[:3]) if value else (0,0,0)
def activity_sort_key(c):
 return gallery_date_key(c,'activity_sort_date')
activity_cols=sorted((c for s in gallery_section('[연구실 주요 활동]') for c in s['columns'] if c['image_count'] and not c.get('hidden_from_activities')),key=activity_sort_key,reverse=True)
home_activity_cards=''.join(figure(c) for c in activity_cols)
carousel=f'''<div class="activity-carousel" aria-label="연구실 활동 슬라이드"><div class="carousel-track" id="home-activity-track" tabindex="0" aria-label="연구실 활동 사진">{home_activity_cards}</div><div class="carousel-controls"><button class="carousel-button" type="button" data-carousel-prev aria-controls="home-activity-track" aria-label="이전 활동">←</button><button class="carousel-button carousel-toggle" type="button" data-carousel-toggle aria-controls="home-activity-track" aria-label="자동 스크롤 일시 정지" aria-pressed="false"><span aria-hidden="true">Ⅱ</span></button><button class="carousel-button" type="button" data-carousel-next aria-controls="home-activity-track" aria-label="다음 활동">→</button></div></div>'''
topic_buttons=''.join(f'<button class="topic-tab" role="tab" id="topic-tab-{i}" aria-controls="topic-panel-{i}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-topic="{i}"><span>{esc(t[0])}</span><span class="topic-arrow" aria-hidden="true">↗</span></button>' for i,t in enumerate(topics))
topic_images=''.join(f'<img class="topic-backdrop{" is-current" if i==0 else ""}" src="{esc(t[2])}" alt="" loading="lazy" decoding="async" draggable="false" data-topic-image="{i}">' for i,t in enumerate(topics))
topic_panels=''.join(f'<div class="topic-panel" id="topic-panel-{i}" role="tabpanel" aria-labelledby="topic-tab-{i}" {"" if i==0 else "hidden"}><div class="topic-copy"><h3>{esc(t[0])}</h3><p>{esc(t[1])}</p>{link("연구 상세 보기","research/"+research_content["fields"][i]["id"],"topic-detail-link")}</div></div>' for i,t in enumerate(topics))
hero_desc='인공지능과 컴퓨터비전을 기반으로 현실 공간을 인지·이해하고, XR과 디지털 트윈을 통해 현실과 가상 세계를 융합하는 기술을 연구합니다.'
home=f'''<section class="page-panel home-panel" data-page="home" id="page-home" aria-label="Home">
 <section class="hero" style="--hero:url('/{lab['hero']}')"><div class="wrap hero-inner"><div class="hero-content"><p class="hero-kicker">CHANGWON NATIONAL UNIVERSITY</p><h1>지능형<br>실감미디어 연구실</h1><p class="hero-en">Intelligent &amp; Immersive Media Lab.</p><p class="hero-description">{hero_desc}</p><div class="actions">{link('연구 분야 보기','research','button primary')}{link('연구실 지원 문의','contact/recruitment','button glass')}</div></div></div></section>
 <section class="home-intro-scene"><div class="intro-stage"><img class="intro-visual" src="./{lab['overview_image']}" alt="" loading="eager" decoding="async"><div class="wrap intro-content"><div class="intro-copy">{intro}</div></div></div></section>
 <section class="home-section soft"><div class="wrap">{heading("Research Overview","",link("전체 연구 분야","research","text-link"))}<div class="topics research-showcase"><div class="topic-stage" data-topic-stage><div class="topic-backdrops" aria-hidden="true">{topic_images}</div>{topic_panels}</div><div class="topic-tabs" role="tablist" aria-label="연구 분야">{topic_buttons}</div></div><div class="actions section-actions">{link("프로젝트 보기","projects","button secondary")}</div></div></section>
 <section class="home-section"><div class="wrap">{heading("Recent Publications","",link("전체 연구실적","publications","text-link"))}<div class="recent-list">{recent_html}</div><div class="actions section-actions">{link("저널 논문","publications/journals","button secondary")}{link("컨퍼런스 논문","publications/conferences","button secondary")}</div></div></section>
 <section class="home-section soft"><div class="wrap">{heading("Lab News & Activities","",link("갤러리 보기","gallery/activities","text-link"))}{carousel}</div></section>
 <section class="home-section"><div class="wrap home-contact"><div>{col_html(hs[7])}<div class="actions">{link("교수 소개","members/professor","button secondary")}{link("연구원 소개","members/current","button secondary")}</div></div><div class="recruit-highlight">{col_html(hs[9])}{link("모집 안내","contact/recruitment","button secondary")}</div></div></section>
 </section>'''
# Members. A profile is data, not an inherited Google Sites nested bullet structure.
prof=members['professor']['sections'][1]['columns']
prof_src=photo_info(prof[0])[0];ph=clean(prof[1]['html'])
prof_name=plain(re.search(r'<h2[^>]*>(.*?)</h2>',ph,re.S)[1]);before=re.split(r'<h3[^>]*>',ph,1)[0]
prof_lines=[plain(x) for x in re.findall(r'<p>(.*?)</p>',before,re.S)]
def contact_value(v):
 v=esc(v)
 v=re.sub(r'([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})',r'<a href="mailto:\1">\1</a>',v)
 return v
prof_meta=''
for line in prof_lines[2:]:
 k,v=line.split(':',1) if ':' in line else ('',line)
 prof_meta+=f'<div><dt>{esc(k.strip())}</dt><dd>{contact_value(v.strip())}</dd></div>'
prof_details=''
for title,body in re.findall(r'<h3[^>]*>(.*?)</h3>(.*?)(?=<h3|$)',ph,re.S):
 label=plain(title).strip("[]")
 if label=="Awards":
  award_rows=''.join(f'<tr><td>{esc(a["date"][:4])}</td><td>{esc(a["title"])}</td><td>{esc(a["issuer"])}</td></tr>' for a in sorted(professor_awards,key=lambda a:a["date"],reverse=True))
  prof_details+=f'<section class="bio-section professor-awards"><h3>Awards</h3><table class="professor-award-table" aria-label="교수 개인 수상"><colgroup><col class="award-year"><col><col class="award-issuer"></colgroup><thead><tr><th scope="col">연도</th><th scope="col">수상 명칭</th><th scope="col">수여 기관</th></tr></thead><tbody>{award_rows}</tbody></table></section>'
 else:
  prof_details+=f'<section class="bio-section"><h3>{esc(label)}</h3><div class="structured-list">{body}</div></section>' 
professor=f'''<article class="professor-card"><div class="professor-profile"><div class="portrait professor-portrait">{media(prof_src,prof_name)}</div><div class="professor-info"><h3>{esc(prof_name)}</h3><p class="position">{esc(prof_lines[0])}</p><p class="position secondary-text">{esc(prof_lines[1])}</p><dl class="info-list">{prof_meta}</dl></div></div><div class="bio-grid">{prof_details}</div></article>'''
def student_card(s):
 cols=s['columns'];src=photo_info(cols[0])[0];h=clean(cols[1]['html']);m=re.search(r'<p[^>]*>(.*?)</p>',h,re.S)
 name=plain(m[1]) if m else ''
 rest=h[m.end():] if m else h
 pub=re.search(r'<p[^>]*>\s*(?:<strong>)?\[Publications\](?:</strong>)?\s*</p>',rest,re.S)
 pi=''
 if pub:
  citations=rest[pub.end():]
  count=len(re.findall(r'<li>',citations))
  pi=f'<details class="member-publications"><summary>Publications <span>{count}</span></summary><div class="structured-list">{citations}</div></details>'
  rest=rest[:pub.start()]
 return f'<article class="member-card"><div class="member-summary"><div class="portrait">{media(src,name)}</div><div class="member-info"><h4>{esc(name)}</h4><div class="member-meta">{rest}</div></div></div>{pi}</article>'
people=members['people']['sections']
def student_grid(a,b):return '<div class="member-grid">'+''.join(student_card(s) for s in people[a:b] if len(s['columns'])==2 and s['columns'][0]['image_count'])+'</div>'
current=''
for title,a,b in [('박사과정 (Ph.D Course)',5,8),("석박사과정 (Combined Master's and Ph.D Course)",9,10),('석사과정 (Master Course)',11,12),('학석사연계과정 / 연구인턴 (Integrated Bachelor & Master / Research Intern)',13,14)]:
 cards=student_grid(a,b)
 current+=f'<div class="member-group"><h3>{esc(title)}</h3>{cards if cards!="<div class=\"member-grid\"></div>" else "<p class=\"empty-note\">공개된 구성원 정보 없음</p>"}</div>'
# Media cards preserve the captions and actual YouTube identifiers.
def videos(sections, separate_text=False, research_demo=False):
 cards=[];text_items=[]
 for s in sections:
  for c in s['columns']:
   h=clean(c['html'])
   parts=re.findall(r'<div class="video-box">.*?</div>|<p[^>]*>.*?</p>',h,re.S)
   pending=None
   for part in parts:
    if 'class="video-box"' in part:
     m=re.search(r'data-video="([\w-]{11})"',part)
     if m:pending=m[1]
    else:
     cap=plain(part)
     if not cap:continue
     if pending:
      thumb=f'./assets/images/video-thumbs/{pending}.jpg'
      if not (ROOT/thumb.removeprefix('./')).exists():thumb=f'https://i.ytimg.com/vi/{pending}/mqdefault.jpg'
      vid_id=f' id="demo-{pending}"' if research_demo else ''
      cards.append(f'<article class="video-card"{vid_id}><button class="video-trigger" data-video="{pending}" type="button" aria-label="{esc(cap)} 영상 재생"><img src="{thumb}" alt="{esc(cap)}" loading="lazy" decoding="async" width="320" height="180"><span class="play-button" aria-hidden="true">▶</span></button><div class="video-caption"><p>{esc(cap)}</p><a class="video-external" href="https://www.youtube.com/watch?v={pending}" target="_blank" rel="noopener noreferrer">YouTube ↗</a></div></article>')
      pending=None
     else:
      if separate_text:text_items.append(f'<li>{esc(cap.lstrip("○ "))}</li>')
      else:cards.append(f'<article class="text-project"><p>{esc(cap)}</p></article>')
 result='<div class="video-grid">'+''.join(cards)+'</div>'
 if text_items:result+='<ul class="undergraduate-text-list">'+''.join(text_items)+'</ul>'
 return result
member_page=page('members',block('members','professor','Professor',professor)+block('members','current','Current Members',current)+block('members','alumni','Alumni',student_grid(15,24))+block('members','undergraduate','Undergraduate',videos(people[25:31])))
# Research content is authored once; references are resolved from the existing
# Publications, Projects and Research Demos source records during the build.
def stable_id(prefix,text):
 return prefix+'-'+hashlib.sha256(text.encode('utf-8')).hexdigest()[:14]
def publication_id(group,record):
 return stable_id('publication',group+'|'+(record.get('doi_or_url') or re.sub(r'^\[\d+\]\s*','',record['citation'])))
def project_id(raw):
 return stable_id('project',plain(raw))
def publication_route(group):
 if group in ('International Journals','Domestic Journals'):return 'journals'
 if 'Conference' in group:return 'conferences'
 if group=='Books':return 'books'
 return 'patents'
pub_records=[(group,record) for group,records in publications.items() for record in records]
project_records=[]
for group,c in zip(('rd','non-rd'),projects['sections'][2]['columns']):
 for row in re.findall(r'<p[^>]*>(.*?)</p>',clean(c['html']),re.S):
  project_records.append((group,row))
demo_records={}
for section in research['sections'][5:]:
 for c in section['columns']:
  for vid,body in re.findall(r'data-video="([\w-]{11})".*?</div>\s*<p[^>]*>(.*?)</p>',c['html'],re.S):
   demo_records[vid]=plain(body)

def resolve_research_ref(ref):
 needle=ref['match']
 if ref['type']=='pub':
  results=[(group,record) for group,record in pub_records if needle in record['citation'] and ('category' not in ref or group==ref['category'])]
  if len(results)!=1:raise ValueError(f'Publication reference {needle!r}: {len(results)} matches')
  group,record=results[0]
  citation=re.sub(r'^\[\d+\]\s*','',record['citation']).strip()
  # Full source citation is maintained, with a separate actual DOI/source link.
  citation=re.split(r'\s+https?://',citation,maxsplit=1)[0]
  path='/publications/'+publication_route(group)+'#'+publication_id(group,record)
  doi=record.get('doi_or_url','')
  external=f' <a class="research-ref-doi" href="{esc(doi)}" target="_blank" rel="noopener noreferrer">{esc(doi.replace("https://doi.org/","DOI: "))} ↗</a>' if doi else ''
  return f'<li><span class="research-ref-type">{esc(group)}</span><a class="research-ref-title" href="{esc(path)}">{esc(citation)}</a>{external}</li>'
 if ref['type']=='project':
  results=[(group,row) for group,row in project_records if needle in plain(row)]
  if len(results)!=1:raise ValueError(f'Project reference {needle!r}: {len(results)} matches')
  group,row=results[0];path='/projects/'+group+'#'+project_id(row)
  return f'<li><span class="research-ref-type">R&amp;D Projects</span><a class="research-ref-title" href="{esc(path)}">{esc(plain(row).lstrip("○ "))}</a></li>'
 if ref['type']=='demo':
  if needle not in demo_records:raise ValueError(f'Unknown demo {needle!r}')
  return f'<li><span class="research-ref-type">Research Demos</span><a class="research-ref-title" href="/research/demos#demo-{esc(needle)}">{esc(demo_records[needle])} <span aria-hidden="true">▶</span></a></li>'
 raise ValueError(ref)

def research_topic(field,t):
 refs=''.join(resolve_research_ref(r) for r in t['references'])
 return f'''<article class="research-subtopic research-reveal" id="research-topic-{esc(t['id'])}" data-research-topic="{esc(t['id'])}" tabindex="-1">
 <h4>{esc(t['title'])}</h4><p class="research-topic-ko">{esc(t['korean'])}</p>
 <p class="research-topic-description">{esc(t['description'])}</p>
 <div class="research-topic-focus"><span>주요 연구 내용</span><p>{esc(t['focus'])}</p></div>
 <details class="research-evidence"><summary>대표 연구실적 및 관련 자료 <span>{len(t['references'])}건</span></summary><ul>{refs}</ul></details>
 </article>'''

def research_flow(field):
 flow=field['flow'];fid=field['id'];topic_map={t['id']:t for t in field['topics']}
 # Each technical path has its own row; auxiliary support/feedback is separate.
 rows=[];first=flow['lanes'][0];first_node=first['nodes'][0]
 for i,lane in enumerate(flow['lanes']):
  topic=lane['topic'];nodes=[]
  for j,(title,desc) in enumerate(lane['nodes']):
   selected=i==0 and j==0
   nodes.append(f'<button type="button" class="research-flow-node" data-flow-node data-flow-topic="{esc(topic)}" data-flow-title="{esc(title)}" data-flow-detail="{esc(desc)}" aria-pressed="{str(selected).lower()}" aria-controls="{esc(fid)}-flow-detail"><span>{esc(title)}</span></button>')
  rows.append(f'<div class="research-flow-row{" is-path-active" if i==0 else ""}" data-flow-path="{esc(topic)}">'+ '<span class="research-flow-edge" aria-hidden="true"></span>'.join(nodes)+'</div>')
 headers=''.join(f'<span>{esc(c)}</span>' for c in flow['columns'])
 fb=flow['feedback']
 # Reserve the maximum height of all selectable descriptions so pointer hover
 # cannot move its own hit target as the description changes.
 detail_sizes=''.join(f'<div><strong>{esc(title)}</strong><p>{esc(desc)}</p></div>' for title,desc in [*(node for lane in flow['lanes'] for node in lane['nodes']), (fb['title'],fb['desc'])])
 return f'''<div class="research-framework research-reveal" data-research-flow>
  <div class="framework-head"><h4>기술 흐름도</h4><span>단계를 선택하여 자세히 보기</span></div>
  <div class="research-flow-columns" aria-hidden="true">{headers}</div>
  <div class="research-flow-network">{''.join(rows)}</div>
  <button type="button" class="research-flow-feedback" data-flow-path="{esc(fb['topic'])}" data-flow-node data-flow-topic="{esc(fb['topic'])}" data-flow-title="{esc(fb['title'])}" data-flow-detail="{esc(fb['desc'])}" aria-pressed="false" aria-controls="{esc(fid)}-flow-detail">
   <span class="feedback-label">{esc(fb['label'])}</span><span class="feedback-title">{esc(fb['title'])}</span></button>
  <div id="{esc(fid)}-flow-detail" class="research-flow-detail">
   <div class="flow-detail-body"><div class="flow-detail-current" aria-live="polite"><strong data-flow-detail-title>{esc(first_node[0])}</strong><p data-flow-detail-copy>{esc(first_node[1])}</p></div><div class="flow-detail-sizer" aria-hidden="true">{detail_sizes}</div></div>
   <a class="research-flow-detail-link" data-flow-detail-link href="/research/{esc(fid)}#research-topic-{esc(first['topic'])}">세부 연구 보기 <span aria-hidden="true">↓</span></a>
  </div>
 </div>'''

research_body=block('research','interests','Research Interests',f'<p class="research-intro">{esc(research_content["overview"])}</p>',class_='research-intro-section')
for i,field in enumerate(research_content['fields']):
 fid=field['id'];name=field['title'];src=topics[i][2]
 field_html=f'''<div class="research-feature">
 <div class="research-overview research-reveal"><p>{esc(field['overview'])}</p><div class="research-feature-image">{media(src,name)}</div></div>
 {research_flow(field)}
 </div><div class="research-subtopics">{''.join(research_topic(field,t) for t in field['topics'])}</div>'''
 research_body+=block('research',fid,name,field_html,class_='research-field rf-'+fid)
research_page=page('research',research_body+block('research','demos','Research Demos',videos(research['sections'][5:],research_demo=True)))
# Projects are categorized by the original R&D / Non-R&D classification, with consistent date columns.
def project_list(c):
 rows=re.findall(r'<p[^>]*>(.*?)</p>',clean(c['html']),re.S)
 h=''
 for row in rows:
  m=re.match(r'\s*○\s*((?:19|20)\d{2}(?:\.?\s*[-–~]\s*(?:19|20)\d{2})?\.?)\s*',row)
  if m:
   h+=f'<article class="project-row" id="{esc(project_id(row))}"><span class="period">{esc(m[1])}</span><p>{row[m.end():]}</p></article>'
  else:h+=f'<article class="project-row" id="{esc(project_id(row))}"><span></span><p>'+row+'</p></article>'
 return '<div class="project-list">'+h+'</div>'
pc=projects['sections'][2]['columns']
project_page=page('projects',block('projects','rd','R&D Projects',project_list(pc[0]))+block('projects','non-rd','Non-R&D Projects',project_list(pc[1])))
# Publications. Same in-page hierarchy; searchable across all original categories.
def publist(group):
 body=''
 for name in group:
  vs=publications[name];years=defaultdict(list)
  for v in vs:years[v['year'] or '연도 미표기'].append(v)
  sk=re.sub(r'[^a-z]+','-',name.lower()).strip('-')
  body+=f'<div class="pub-category" id="pub-{sk}"><h3>{esc(name)} <span class="result-count">{len(vs)}</span></h3>'
  for year,items in sorted(years.items(),key=lambda x:x[0],reverse=True):
   body+=f'<div class="pub-year"><h4>{esc(year)}</h4><div class="year-entries">'
   for v in items:
    raw=clean(v['html'])
    # Preserve original citation phrasing, while separating its number from the body.
    m=re.match(r'<p[^>]*>\s*(\[\d+\])\s*(.*?)</p>\s*$',raw,re.S)
    number=m[1] if m else '';citation=m[2] if m else raw
    series=f'<span class="publication-series">{esc(v["publication_series"])}</span>' if v.get("publication_series") else ''
    body+=f'<article class="pub-item" id="{esc(publication_id(name,v))}" data-year="{esc(v["year"])}"><span class="citation-number">{esc(number)}</span><div>{citation}{series}</div></article>'
   body+='</div></div>'
  body+='</div>'
 return body
ys=sorted({v['year'] for vs in publications.values() for v in vs if v['year']},reverse=True)
filter_html='<div class="pub-toolbar"><label class="search-field"><span>연구실적 검색</span><input id="pub-search" type="search" placeholder="제목, 저자, 등록번호, DOI 검색"></label><label>연도<select id="pub-year"><option value="">전체 연도</option>'+''.join(f'<option value="{y}">{y}</option>' for y in ys)+'</select></label><span id="pub-count" aria-live="polite"></span></div><p class="no-results" hidden>검색 결과가 없습니다.</p>'
pub_groups=[('journals','Journals',['International Journals','Domestic Journals']),('conferences','Conferences',['International Conferences','International Conference Proceedings','Domestic Conferences']),('books','Books',['Books']),('patents','Patents',['International Patents','Domestic Patents','Software Copyrights'])]
pub_page=page('publications',filter_html+''.join(block('publications',k,t,publist(names),class_='publication-section') for k,t,names in pub_groups))
# Gallery: one captioned card per original image, not inherited row groupings.
def gallery_grid(ss):
 return '<div class="photo-grid">'+''.join(figure(c) for s in ss for c in s['columns'] if c['image_count'])+'</div>'
def award_sort_key(c):
 # Keep each award ceremony together; within it, award distinction and suffix number ascend.
 year,month,day=gallery_date_key(c,'award_sort_date')
 caption=re.sub(r'\s+',' ',c['text']).strip()
 award=re.search(r'(최우수상|우수논문상|Best Paper Award|대상|금상|은상|동상|장려상|우수상)\s*(\d*)$',caption,re.I)
 event=caption[:award.start()].strip() if award else caption
 # Different spellings of the same KIIT contest in the migrated source.
 event=event.replace('대학생논문경진대회','대학생 논문경진대회')
 rank={'대상':0,'금상':1,'최우수상':2,'은상':3,'우수상':4,'우수논문상':4,'best paper award':4,'동상':5,'장려상':6}.get(award[1].lower(),7) if award else 7
 number=int(award[2] or 0) if award else 0
 # Group the same event even if one certificate carries day precision and another does not.
 return (-year,-month,-day,event,rank,number,caption)
def sorted_gallery_grid(cols):
 return '<div class="photo-grid">'+''.join(figure(c) for c in cols)+'</div>'
award_cols=sorted((c for s in gallery_section('[연구실 수상 내용]') for c in s['columns'] if c['image_count']),key=award_sort_key)
gallery_page=page('gallery',block('gallery','activities','Activities',sorted_gallery_grid(activity_cols))+block('gallery','equipment','Equipment',gallery_grid(gallery_section('[연구실 보유 기자재]')))+block('gallery','awards','Awards',sorted_gallery_grid(award_cols)))
# Lectures: keep full source semester and course lines; group into clean timeline rows.
def lecture_list(s):
 html_=col_html(s);ps=re.findall(r'<p[^>]*>(.*?)</p>',html_,re.S)
 result='';term='';items=[]
 def row(t,ls):return f'<article class="lecture-row"><strong>{t}</strong><div>{"".join("<p>"+p+"</p>" for p in ls)}</div></article>'
 for p in ps:
  if re.match(r'^\s*\[20\d{2}/[12]\]',plain(p)):
   if term or items:result+=row(term,items)
   term=p;items=[]
  else:items.append(p)
 if term or items:result+=row(term,items)
 return '<div class="lecture-list">'+result+'</div>'
lecture_page=page('lectures',block('lectures','present','Present',lecture_list(lectures[3]))+block('lectures','previous','Previous',lecture_list(lectures[5])))
# Contact: recruitment and lab rules belong exclusively in this top-level page.
contact_location=f'''<div class="contact-layout"><article class="contact-info"><h3>국립창원대학교 지능형 실감미디어 연구실</h3><dl class="info-list"><div><dt>교수 연구실</dt><dd>국립창원대학교 국제교류원(사림아너스) 203호</dd></div><div><dt>학생 연구실</dt><dd>국립창원대학교 4호관(EON관) 201호·202호</dd></div><div><dt>주소</dt><dd>경상남도 창원시 의창구 창원대학로 20 (51140)</dd></div><div><dt>Email</dt><dd><a href="mailto:sjyu@changwon.ac.kr">sjyu@changwon.ac.kr</a></dd></div><div><dt>Tel.</dt><dd><a href="tel:+82552133098">055-213-3098</a></dd></div></dl></article><article class="location-card"><div class="campus-graphic">{logo("university-kor.png","국립창원대학교","campus-logo-light")}{logo("university-kor-white.webp","국립창원대학교","campus-logo-dark")}</div><div><h3>찾아오시는 길</h3><p>국립창원대학교 4호관(EON관) 및 국제교류원(사림아너스)</p><a class="button secondary" href="https://www.google.com/maps/search/?api=1&amp;query=Changwon+National+University" target="_blank" rel="noopener noreferrer">캠퍼스 위치 보기 ↗</a></div></article></div>'''
recruit_raw=col_html(recruitment['detail'][0]);recruit_ps=re.findall(r'<p[^>]*>(.*?)</p>',recruit_raw,re.S)
recruit_parts=[];title='';rows=[];intro_text=''
for p in recruit_ps:
 if re.match(r'<strong>\s*○\s*',p):
  if title:recruit_parts.append((title,rows))
  title=plain(p).lstrip('○ ');rows=[]
 elif not title:intro_text+='<p>'+p+'</p>'
 else:rows.append(p)
if title:recruit_parts.append((title,rows))
recruit_body='<div class="recruit-intro">'+intro_text+'</div><div class="recruit-grid">'
for title,rows in recruit_parts:
 bits='';items=[]
 for r in rows:
  if r.startswith('- '):items.append('<li>'+r[2:]+'</li>')
  else:
   if items:bits+='<ul>'+''.join(items)+'</ul>';items=[]
   bits+='<p>'+r+'</p>'
 if items:bits+='<ul>'+''.join(items)+'</ul>'
 recruit_body+=f'<article class="recruit-panel"><h3>{esc(title)}</h3>{bits}</article>'
recruit_body+='</div><div class="recruit-contact">'+col_html(recruitment['home'][1])+'</div>'
# Home recruitment intro is preserved on Home; the Notion destination is maintained only here.
contact_page=page('contact',block('contact','location','Location',contact_location)+block('contact','recruitment','Recruitment',recruit_body))
all_pages=home+member_page+research_page+project_page+pub_page+gallery_page+lecture_page+contact_page
css_version=hashlib.sha256((ROOT/'assets/css/style.css').read_bytes()).hexdigest()[:10]
js_version=hashlib.sha256((ROOT/'assets/js/main.js').read_bytes()).hexdigest()[:10]
header=f'''<header class="site-header"><div class="wrap header-inner"><a href="#home" class="brand" aria-label="지능형 실감미디어 연구실 홈페이지">{lab_brand()}</a><nav class="main-nav" aria-label="주 메뉴">{navbar()}</nav><div class="header-actions"><button type="button" class="theme-toggle" aria-label="라이트 모드로 전환" title="라이트 모드로 전환"><svg class="theme-sun" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4m0-14.2-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg><svg class="theme-moon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.9 13.4A9 9 0 0 1 10.6 3.1 9 9 0 1 0 20.9 13.4Z"/></svg></button><button type="button" class="menu-toggle" aria-label="메뉴 열기" aria-expanded="false"><span></span><span></span><span></span></button></div></div></header>'''
document=f'''<!doctype html><html lang="ko" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><script>(()=>{{try{{if(localStorage.getItem("imlab-theme")==="light")document.documentElement.dataset.theme="light"}}catch{{}}}})();</script><title>IMLab | 지능형 실감미디어 연구실 · 국립창원대학교</title><meta name="description" content="국립창원대학교 지능형 실감미디어 연구실 | Spatial AI, Computer Vision, XR, Digital Twins, Generative AI"><meta property="og:title" content="IMLab | 지능형 실감미디어 연구실"><meta property="og:image" content="https://cwnuimlab.github.io/{lab['hero']}"><meta property="og:url" content="https://cwnuimlab.github.io/"><link rel="canonical" href="https://cwnuimlab.github.io/"><link rel="icon" href="./favicon.ico"><link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css"><link rel="stylesheet" href="./assets/css/style.css?v={css_version}"><script defer src="./assets/js/main.js?v={js_version}"></script></head><body data-active-page="home"><a class="skip" href="#main">본문 바로가기</a>{header}<main id="main">{all_pages}</main>{footer()}<dialog class="media-dialog"><button class="dialog-close" type="button" aria-label="닫기">×</button><div class="dialog-content"></div></dialog><button class="back-top" type="button" aria-label="맨 위로 이동" hidden>↑</button><noscript><p class="noscript">메뉴 전환을 사용하려면 JavaScript를 활성화하세요.</p><style>.page-panel[hidden]{{display:block!important}}</style></noscript></body></html>'''
# Normalize known contact strings without altering other content.
document=document.replace('○ sjyu@changwon.ac.kr / 055-213-3098','○ <a href="mailto:sjyu@changwon.ac.kr">sjyu@changwon.ac.kr</a> / <a href="tel:+82552133098">055-213-3098</a>')
# Every entry path receives a real HTML document with the correct initial page,
# root-relative assets, and top-level canonical. The main script switches panels
# and normalizes directory slashes and legacy hash URLs.
route_names={route for route in ROUTES}
route_names.update(route+'/'+key for route,(_,_,tabs) in ROUTES.items() for key,_ in tabs)
document=re.sub(r'href="#([^"]+)"',lambda m:'href="/'+m[1]+'"' if m[1] in route_names else m[0],document)
document=document.replace('="./assets/','="/assets/').replace('="./favicon.ico"','="/favicon.ico"')
def entry_document(page_name):
 title=('IMLab' if page_name=='home' else ROUTES[page_name][0]+' | IMLab')+' · 국립창원대학교'
 canonical='https://cwnuimlab.github.io/'+page_name
 out=re.sub(r'<title>.*?</title>','<title>'+esc(title)+'</title>',document,count=1)
 out=out.replace('content="https://cwnuimlab.github.io/"><link rel="canonical" href="https://cwnuimlab.github.io/"','content="'+canonical+'"><link rel="canonical" href="'+canonical+'"',1)
 out=out.replace('<body data-active-page="home">','<body data-active-page="'+page_name+'">',1)
 if page_name!='home':
  out=out.replace('data-page="home" id="page-home" aria-label="Home">','data-page="home" id="page-home" aria-label="Home" hidden>',1)
  out=re.sub(r'(data-page="'+page_name+r'"[^>]+) hidden>',r'\1>',out,count=1)
 return out
entries={name:entry_document(name) for name in ROUTES}
(ROOT/'index.html').write_text(entries['home'],encoding='utf-8')
for route in sorted(route_names):
 path=ROOT/route/'index.html';path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(entries[route.split('/')[0]],encoding='utf-8')
# Legacy directory aliases render the canonical parent without an extra network hop.
for old,route in ALIASES.items():
 if old.rstrip('/') in route_names:continue
 path=ROOT/old/'index.html';path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(entries[route.split('/')[0]],encoding='utf-8')
(ROOT/'404.html').write_text('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>페이지를 찾을 수 없습니다 | IMLab</title></head><body><h1>페이지를 찾을 수 없습니다.</h1><p><a href="/home">홈으로 돌아가기</a></p></body></html>',encoding='utf-8')
# Subsections are anchors within the same parent content: use their parent
# canonical and list the distinct page documents in the sitemap.
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://cwnuimlab.github.io/'+r+'</loc></url>' for r in ROUTES)+'</urlset>',encoding='utf-8')
(ROOT/'.nojekyll').touch()
print('Built',len(route_names),'real page paths and legacy aliases.')
