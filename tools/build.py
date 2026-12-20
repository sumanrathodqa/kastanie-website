#!/usr/bin/env python3
"""Generate all static EN/DE pages from the two shared bilingual JSON sources."""
from pathlib import Path
import json
from html import escape as E
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
PLANTS=json.loads((ROOT/'content/plants.json').read_text(encoding='utf-8'))
SITE=json.loads((ROOT/'content/site.json').read_text(encoding='utf-8'))
for p in PLANTS:
    assert p['id'] and p['en'] and p['de'] and p['sources'] and p['images']
    for img in p['images']: assert (ROOT/'img/plants'/img['file']).exists()

def home(l): return 'index.html' if l=='de' else 'en.html'
def library(l): return 'pflanzen.html' if l=='de' else 'plants.html'
def detail(l,p): return f"{'pflanze' if l=='de' else 'plant'}-{p['id']}.html"
def other(l): return 'en' if l=='de' else 'de'
def url(f): return 'https://kastanie.wien/' + ('' if f=='index.html' else f)
def t(l,k): return E(SITE[l][k],quote=True)
def write(f,s): (ROOT/f).write_text(s,encoding='utf-8')

def image(p,l,i=0,cls='',loading='lazy'):
    img=p['images'][i]
    alt=p[l]['alt' if i==0 else 'alt2']
    return f'<img class="{cls}" src="img/plants/{img["file"]}" width="{img["width"]}" height="{img["height"]}" alt="{E(alt)}" loading="{loading}" decoding="async">'

def layout(l,file,altfile,title,description,body):
    h=home(l)
    de_file=file if l=='de' else altfile
    en_file=file if l=='en' else altfile
    return f'''<!doctype html>
<html lang="{t(l,'locale')}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | Kastanie</title><meta name="description" content="{E(description)}">
<link rel="canonical" href="{url(file)}"><link rel="alternate" hreflang="de-AT" href="{url(de_file)}"><link rel="alternate" hreflang="en" href="{url(en_file)}"><link rel="alternate" hreflang="x-default" href="{url(en_file)}">
<link rel="icon" href="favicon.png" type="image/png"><meta name="theme-color" content="#24472e"><link rel="stylesheet" href="assets/digital.css?v=1">
</head><body>
<a class="skip" href="#main">{t(l,'skip')}</a>
<header class="header"><div class="wrap header-inner">
<a href="{h}" class="brand" aria-label="Kastanie – {t(l,'home')}"><img src="mark.png" alt="" width="58" height="58"><strong>Kastanie</strong></a>
<nav class="nav" aria-label="{t(l,'home')}"><a href="{library(l)}">{t(l,'library')}</a><a href="{h}#care">{t(l,'care')}</a><a href="{h}#help">{t(l,'help')}</a></nav>
<a href="{altfile}" class="lang" lang="{other(l)}" hreflang="{other(l)}" aria-label="{t(l,'switch')}">{t(l,'language')}</a></div></header>
<main id="main">{body}</main>
<footer class="footer" id="impressum"><div class="wrap footer-grid">
<div><strong>Kastanie Grünbrücke e.U.</strong><div>{t(l,'footerTag')}</div><a href="mailto:hallo@kastanie.wien">hallo@kastanie.wien</a></div>
<nav class="foot-links" aria-label="{t(l,'legal')}"><a href="impressum.html">{t(l,'legal')}</a><a href="{'datenschutz.html' if l=='de' else 'privacy.html'}">{t(l,'privacy')}</a></nav></div></footer>
<script defer src="assets/digital.js?v=1"></script></body></html>'''

def card(l,p):
    lp=p[l]; href=detail(l,p)
    search=' '.join([p['en']['name'],p['de']['name'],p['botanical'],*p['synonyms']])
    light=' '.join(p['light'])
    tag=t(l,'low') if 'low' in p['light'] else t(l,'sunny') if 'sunny' in p['light'] else t(l,'indirect')
    return f'''<article class="plant-card" data-search="{E(search)}" data-light="{light}" data-water="{p['water']}" data-pet="{str(p['petSafe']).lower()}">
<a class="card-photo" href="{href}" tabindex="-1" aria-hidden="true">{image(p,l)}</a>
<div class="card-body"><div><h3><a href="{href}">{E(lp['name'])}</a></h3><p class="latin">{E(p['botanical'])}</p></div>
<p class="card-intro">{E(lp['intro'])}</p><div class="chips"><span class="chip">{tag}</span><span class="chip">{t(l,p['water'])}</span></div>
<p class="card-note">{t(l,'petGood' if p['petSafe'] else 'petWarning')}</p>
<a class="text-link" href="{href}">{t(l,'details')} <span aria-hidden="true">→</span></a></div></article>'''

def help_section(l):
    mailto='mailto:hallo@kastanie.wien?subject='+quote(SITE[l]['emailSubject'])+'&amp;body='+quote(SITE[l]['emailBody'])
    return f'''<section class="help-section" id="help"><div class="wrap help-grid"><div>
<h2>{t(l,'helpTitle')}</h2><p>{t(l,'helpLead')}</p></div><div>
<p><a class="email" href="mailto:hallo@kastanie.wien">hallo@kastanie.wien</a></p><div class="buttons"><a class="button" href="{mailto}">{t(l,'send')} <span aria-hidden="true">↗</span></a><button type="button" class="button secondary" data-copy-email data-success="{t(l,'copied')}" data-failure="{t(l,'copyFail')}">{t(l,'copy')}</button></div><p class="copy-status" role="status" aria-live="polite" data-copy-status></p><p class="note">{t(l,'helpNote')}</p></div></div></section>'''

def homepage(l):
    s=SITE[l]
    lightcards=''
    for i,(heading,desc) in enumerate(s['lightCards']):
        key=('low','indirect','sunny')[i]
        dots=''.join(f'<i class="{"on" if j < (i+1)*3 else ""}"></i>' for j in range(9))
        lightcards+=f'<article class="light-card"><div class="light-diagram" aria-hidden="true">{dots}</div><h3>{E(heading)}</h3><p>{E(desc)}</p><a class="text-link" href="{library(l)}?light={key}">{t(l,"explore")} →</a></article>'
    carecards=''.join(f'<article class="care-card"><h3>{E(h)}</h3><p>{E(d)}</p></article>' for h,d in s['careCards'])
    body=f'''<section class="hero"><div class="wrap hero-grid"><div class="hero-copy"><h1>{E(s['headline'][0])}<br><em>{E(s['headline'][1])}</em></h1>
<p class="hero-lead">{t(l,'heroLead')}</p><div class="buttons"><a class="button" href="{library(l)}">{t(l,'find')} <span aria-hidden="true">→</span></a><a class="text-link" href="#easy">{t(l,'explore')} ↓</a></div></div>
<figure class="hero-photo"><img src="img/service-green-home-real.webp" width="760" height="950" alt="{t(l,'heroAlt')}" fetchpriority="high"><figcaption>{t(l,'heroNote')}</figcaption></figure></div></section>
<section class="section" id="easy"><div class="wrap"><div class="section-head"><div><h2>{t(l,'discoverTitle')}</h2><p>{t(l,'discoverLead')}</p></div><a class="text-link" href="{library(l)}">{t(l,'viewAll')} →</a></div>
<div class="plants">{''.join(card(l,p) for p in PLANTS[:4])}</div></div></section>
<section class="section light-section" id="light"><div class="wrap"><div class="section-head"><div><h2>{t(l,'lightTitle')}</h2><p>{t(l,'lightLead')}</p></div></div><div class="light-cards">{lightcards}</div><p class="note">{t(l,'lightTip')} <a href="https://extension.umn.edu/garden-and-home/yard-and-garden/gardening-in-minnesota/lighting-for-indoor-plants">University of Minnesota Extension</a></p></div></section>
<section class="section" id="care"><div class="wrap"><h2>{t(l,'careTitle')}</h2><div class="care-cards">{carecards}</div></div></section>
{help_section(l)}'''
    return layout(l,home(l),home(other(l)),s['tagline'],s['heroLead'],body)

def options(l,keys,first):
    return '<option value="">'+t(l,first)+'</option>'+''.join(f'<option value="{x}">{t(l,x)}</option>' for x in keys)
def catalogue(l):
    body=f'''<section class="catalog-intro"><div class="wrap"><h1>{t(l,'catalogTitle')}</h1><p>{t(l,'catalogLead')}</p></div></section>
<section class="catalog"><div class="wrap"><form class="filters" data-filters>
<div class="filter"><label for="plant-search">{t(l,'search')}</label><input id="plant-search" type="search" placeholder="{t(l,'searchPlaceholder')}" autocomplete="off"></div>
<div class="filter"><label for="light">{t(l,'lightLabel')}</label><select id="light">{options(l,['low','indirect','sunny'],'allLight')}</select></div>
<div class="filter"><label for="water">{t(l,'waterLabel')}</label><select id="water">{options(l,['dry','check','regular'],'allWater')}</select></div>
<div class="filter-bottom"><label class="checkbox-label"><input id="pet" type="checkbox">{t(l,'petLabel')}</label><button class="clear" type="reset">{t(l,'clear')}</button></div></form>
<p class="note">{t(l,'catalogNote')}</p><p class="results" role="status" aria-live="polite"><span data-count>{len(PLANTS)}</span> {t(l,'results')}</p>
<div class="plants">{''.join(card(l,p) for p in PLANTS)}</div>
<p class="empty" data-empty hidden>{t(l,'empty')}</p><p class="note">{t(l,'petNote')}</p></div></section>'''
    return layout(l,library(l),library(other(l)),SITE[l]['catalogTitle'],SITE[l]['catalogLead'],body)
def profile(l,p):
    person=p[l]
    def photo(i):
        im=p['images'][i]; return f'<figure class="gallery {"second-photo" if i else ""}">{image(p,l,i,loading="lazy" if i else "eager")}<figcaption>{t(l,"credits")}: <a href="{E(im["url"])}">{E(im["credit"])}</a></figcaption></figure>'
    items=''.join(f'<div><dt>{t(l,label)}</dt><dd>{E(person[key])}</dd></div>' for label,key in [('lightDetail','light'),('waterDetail','watering'),('placeDetail','placement'),('seasonDetail','season'),('watchDetail','warning')])
    sources=''.join(f'<li><a href="{E(src)}">{E("ASPCA" if "aspca.org" in src else "NC State Extension – "+p["botanical"])}</a></li>' for src in p['sources'])
    body=f'''<section class="detail-main"><div class="wrap"><a class="back" href="{library(l)}">← {t(l,'back')}</a><div class="detail-grid"><div>{''.join(photo(i) for i in range(len(p['images'])))}</div>
<div class="detail-copy"><h1>{E(person['name'])}</h1><p class="latin">{E(p['botanical'])}</p><p class="detail-intro">{E(person['intro'])}</p>
<div class="pet-warning"><p><strong>{t(l,'petGood' if p['petSafe'] else 'petWarning')}</strong></p><p>{t(l,'petNote')}</p></div><dl class="detail-list">{items}</dl>
<details class="sources"><summary>{t(l,'sources')}</summary><ul>{sources}</ul></details></div></div></div></section>
<section class="section details-related"><div class="wrap"><div class="section-head"><h2>{t(l,'related')}</h2><a class="text-link" href="{library(l)}">{t(l,'viewAll')} →</a></div><div class="plants">{''.join(card(l,x) for x in PLANTS if x['id']!=p['id'])}</div></div></section>'''
    return layout(l,detail(l,p),detail(other(l),p),person['name']+' – '+SITE[l]['details'],person['intro'],body)

for lang in ['de','en']:
    write(home(lang),homepage(lang))
    write(library(lang),catalogue(lang))
    for plant in PLANTS: write(detail(lang,plant),profile(lang,plant))
print(f"Generated {2*(2+len(PLANTS))} bilingual pages.")
