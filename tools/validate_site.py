#!/usr/bin/env python3
"""
Offline HTML + CSS checker for the Grockers website (Code Miners, CSC-114).

It applies the main rules that the W3C Markup Validator (Nu HTML Checker) and the
W3C CSS Validator report, so the pages can be checked without Internet access.
It does NOT replace the official services; run those as well before submission.

Usage:  python3 tools/validate_site.py            (from the website folder)
"""
import re, sys, glob, os
from html.parser import HTMLParser
from html.entities import html5 as HTML5_ENTITIES

VOID = {"area","base","br","col","embed","hr","img","input","link","meta","source","track","wbr"}
OPT_END = {"li","p","td","th","tr","thead","tbody","tfoot","option","dt","dd"}
OBSOLETE = {"center","font","big","strike","tt","marquee","frame","frameset","acronym","applet","basefont","dir"}
OBS_ATTR = {"align","bgcolor","border","cellpadding","cellspacing","valign","hspace","vspace","background","clear","nowrap","frameborder"}
BLOCK_IN_P = {"address","article","aside","blockquote","details","dialog","div","dl","fieldset","figcaption","figure","footer","form",
              "h1","h2","h3","h4","h5","h6","header","hgroup","hr","main","menu","nav","ol","p","pre","search","section","table","ul"}
GLOBAL = {"id","class","style","title","lang","dir","hidden","tabindex","role","accesskey","autofocus","contenteditable","draggable",
          "spellcheck","translate","inert","slot","is","itemprop","itemscope","itemtype","itemid","itemref","enterkeyhint","inputmode",
          "nonce","popover","autocapitalize","writingsuggestions"}
ATTRS = {
 "html":{"lang","manifest"},"meta":{"charset","name","content","http-equiv","media"},"link":{"rel","href","type","sizes","media","as","crossorigin","integrity","hreflang"},
 "a":{"href","target","rel","download","hreflang","type","referrerpolicy","ping"},"img":{"src","alt","width","height","srcset","sizes","loading","decoding","crossorigin","usemap","ismap","referrerpolicy","fetchpriority"},
 "input":{"type","name","value","placeholder","required","checked","disabled","readonly","min","max","step","minlength","maxlength","pattern","autocomplete","size","multiple","accept","list","form","for","src","alt","width","height","formaction","formmethod","formnovalidate","formtarget","formenctype","dirname"},
 "label":{"for","form"},"button":{"type","name","value","disabled","form","formaction","formmethod","formnovalidate","formtarget","formenctype","popovertarget","popovertargetaction"},
 "form":{"action","method","enctype","novalidate","target","autocomplete","name","accept-charset","rel"},"textarea":{"name","rows","cols","placeholder","required","minlength","maxlength","disabled","readonly","wrap","autocomplete","form","dirname"},
 "select":{"name","required","multiple","size","disabled","autocomplete","form"},"option":{"value","selected","disabled","label"},"optgroup":{"label","disabled"},
 "td":{"colspan","rowspan","headers"},"th":{"colspan","rowspan","headers","scope","abbr"},"col":{"span"},"colgroup":{"span"},"table":set(),"ol":{"start","reversed","type"},"li":{"value"},
 "script":{"src","type","async","defer","crossorigin","integrity","nomodule","referrerpolicy"},"dialog":{"open"},"details":{"open","name"},"time":{"datetime"},"blockquote":{"cite"},"q":{"cite"},
 "iframe":{"src","srcdoc","name","width","height","allow","allowfullscreen","loading","referrerpolicy","sandbox"},"fieldset":{"disabled","form","name"},"output":{"for","form","name"},
 "progress":{"value","max"},"meter":{"value","min","max","low","high","optimum"},"source":{"src","srcset","type","media","sizes","width","height"},"video":{"src","controls","width","height","poster","autoplay","loop","muted","preload","playsinline"},
 "audio":{"src","controls","autoplay","loop","muted","preload"},"area":{"alt","coords","shape","href"},"map":{"name"},"base":{"href","target"},"style":{"media","type"},"abbr":set(),
}
def attr_ok(tag, a):
    return a in GLOBAL or a.startswith("data-") or a.startswith("aria-") or a in ATTRS.get(tag,set()) or (a.startswith("on") and False)

class Checker(HTMLParser):
    def __init__(self, fname):
        super().__init__(convert_charrefs=False)
        self.f=fname; self.stack=[]; self.err=[]; self.warn=[]
        self.ids={}; self.labels_for=[]; self.refs=[]; self.inputs=[]; self.headings=[]; self.links=[]
        self.seen_doctype=False; self.title=None; self.in_title=False; self.h1=0; self.text_buf=[]
        self.has_charset=False; self.has_viewport=False; self.has_lang=False; self.imgs=0
    def E(s,m): s.err.append((s.getpos()[0],m))
    def W(s,m): s.warn.append((s.getpos()[0],m))
    def handle_decl(s,d):
        if d.strip().lower()=="doctype html": s.seen_doctype=True
        else: s.E("Bad or non-HTML5 doctype: %s"%d)
    def handle_entityref(s,name):
        if (name+";") not in HTML5_ENTITIES and name not in HTML5_ENTITIES:
            s.E("Unknown named character reference &%s;"%name)
    def handle_data(s,d):
        if s.in_title: s.text_buf.append(d)
        if "&" in d and not re.search(r"&",d)==None:
            pass
    def unknown_decl(s,d): pass
    def parent_tags(s): return [t for t,_ in s.stack]
    def handle_startendtag(s,tag,attrs):
        s.handle_starttag(tag,attrs)
        if tag not in VOID: s.handle_endtag(tag)
        else: s.W("Trailing slash on void element <%s> has no effect"%tag)
    def handle_starttag(s,tag,attrs):
        a=dict(attrs); names=[k for k,_ in attrs]
        if len(set(names))!=len(names): s.E("Duplicate attribute on <%s>"%tag)
        if tag in OBSOLETE: s.E("Obsolete element <%s>"%tag)
        for k in names:
            if k in OBS_ATTR and k not in ATTRS.get(tag,set()): s.E("Obsolete attribute %s on <%s>"%(k,tag))
            elif not attr_ok(tag,k) and not k.startswith("on"):
                s.E("Attribute %s not allowed on element <%s>"%(k,tag))
            if k.startswith("on"): s.W("Inline event handler %s on <%s> (avoid; keep JS in .js files)"%(k,tag))
        if "style" in a: s.W("Inline style on <%s>"%tag)
        if "id" in a:
            if a["id"] in s.ids: s.E("Duplicate ID '%s'"%a["id"])
            s.ids[a["id"]]=s.getpos()[0]
            if re.search(r"\s",a["id"]) or a["id"]=="": s.E("Bad ID value '%s'"%a["id"])
        par=s.stack[-1][0] if s.stack else None
        # implicit closing of p / li / td etc.
        if tag in BLOCK_IN_P and "p" in [t for t,_ in s.stack[-1:]] : s.stack.pop()
        if tag=="li" and par=="li": s.stack.pop(); par=s.stack[-1][0] if s.stack else None
        if tag in("td","th") and par in("td","th"): s.stack.pop(); par=s.stack[-1][0]
        if tag=="tr" and par in("td","th"): s.stack.pop(); s.stack.pop() if s.stack and s.stack[-1][0]=="tr" else None; par=s.stack[-1][0] if s.stack else None
        ps=s.parent_tags()
        # content model checks
        if tag=="li" and par not in("ul","ol","menu"): s.E("Element <li> not a child of ul/ol/menu")
        if par in("ul","ol") and tag not in("li","script","template"): s.E("Element <%s> not allowed as child of <%s>"%(tag,par))
        if tag in("td","th") and par!="tr": s.E("<%s> not in <tr>"%tag)
        if tag=="tr" and par not in("table","thead","tbody","tfoot"): s.E("<tr> parent invalid")
        if tag=="a" and "a" in ps: s.E("<a> inside <a>")
        if tag=="button" and ("a" in ps or "button" in ps): s.E("<button> nested inside interactive element")
        if tag=="a" and "button" in ps: s.E("<a> inside <button>")
        if tag=="form" and "form" in ps: s.E("<form> nested in <form>")
        if tag=="label" and "label" in ps: s.E("<label> inside <label>")
        if par=="p" and tag in BLOCK_IN_P: s.E("<%s> not allowed inside <p>"%tag)
        if tag in("div","section","article","nav","header","footer","main","ul","ol","table","form","h1","h2","h3","h4","h5","h6","p") and any(t in("span","strong","em","b","i","small","a","label","button") for t in ps[-1:]):
            if not (tag in ("div","p") and "a" in ps[-1:] ) :
                if ps[-1] in("span","strong","em","b","i","small","label","button") : s.E("Block element <%s> inside phrasing element <%s>"%(tag,ps[-1]))
        if tag=="header" and ("header" in ps or "footer" in ps): s.W("<header> inside header/footer")
        if tag=="main":
            if "main" in ps: s.E("Duplicate <main>")
        if tag=="html":
            s.has_lang = bool(a.get("lang"))
        if tag=="meta":
            if "charset" in a: s.has_charset=True
            if a.get("name")=="viewport": s.has_viewport=True
        if tag=="title": s.in_title=True
        if tag in("h1","h2","h3","h4","h5","h6"):
            lvl=int(tag[1]); s.headings.append((s.getpos()[0],lvl))
            if lvl==1: s.h1+=1
        if tag=="img":
            s.imgs+=1
            if "alt" not in a: s.E("<img> without alt attribute")
            if "src" not in a: s.E("<img> without src")
            for d in("width","height"):
                if d in a and not re.fullmatch(r"\d+(\.\d+)?",a[d]): s.E("Bad %s value '%s' on img"%(d,a[d]))
        if tag=="a":
            if "href" in a: s.links.append((s.getpos()[0],a["href"]))
        if tag=="link" and a.get("rel")=="stylesheet": s.links.append((s.getpos()[0],a.get("href","")))
        if tag=="script" and "src" in a: s.links.append((s.getpos()[0],a["src"]))
        if tag=="label" and "for" in a: s.labels_for.append((s.getpos()[0],a["for"]))
        if tag in("input","select","textarea"):
            t=a.get("type","text") if tag=="input" else tag
            if t not in("hidden","submit","button","reset","image"):
                wrapped = "label" in ps
                s.inputs.append((s.getpos()[0],tag,t,a.get("id"),("aria-label" in a or "aria-labelledby" in a or "title" in a or wrapped)))
            if tag=="input" and t not in {"text","search","tel","url","email","password","date","month","week","time","datetime-local","number","range","color","checkbox","radio","file","submit","image","reset","button","hidden"}:
                s.E("Bad value '%s' for attribute type on input"%t)
            if t=="email" and "pattern" in a: pass
        if tag=="input" and t in("checkbox","radio") and "name" not in a and False: pass
        if tag=="button" and "type" not in a: s.W("<button> without type attribute")
        for k in("aria-labelledby","aria-describedby","aria-controls"):
            if k in a: s.refs.append((s.getpos()[0],k,a[k].split()))
        if tag=="a" and a.get("href")=="#" : pass
        if tag not in VOID: s.stack.append((tag,s.getpos()[0]))
    def handle_endtag(s,tag):
        if tag=="title": s.in_title=False; s.title="".join(s.text_buf).strip()
        if tag in VOID: s.E("End tag for void element <%s>"%tag); return
        if tag=="p" and not any(t=="p" for t,_ in s.stack): s.E("Stray end tag </p>"); return
        while s.stack and s.stack[-1][0]!=tag and s.stack[-1][0] in OPT_END: s.stack.pop()
        if not s.stack or s.stack[-1][0]!=tag:
            if any(t==tag for t,_ in s.stack):
                while s.stack and s.stack[-1][0]!=tag:
                    t,l=s.stack.pop(); s.E("Unclosed element <%s> (opened line %d)"%(t,l))
                s.stack.pop()
            else: s.E("Stray end tag </%s>"%tag)
        else: s.stack.pop()
    def finish(s, folder):
        for t,l in s.stack:
            if t not in OPT_END and t not in("html","body"): s.err.append((l,"Unclosed element <%s>"%t))
        if not s.seen_doctype: s.err.append((1,"Missing <!DOCTYPE html>"))
        if not s.has_lang: s.err.append((1,"<html> lacks lang attribute"))
        if not s.has_charset: s.err.append((1,"Missing <meta charset>"))
        if not s.has_viewport: s.warn.append((1,"Missing viewport meta"))
        if not s.title: s.err.append((1,"Missing or empty <title>"))
        if s.h1!=1: s.warn.append((1,"Page has %d <h1> elements"%s.h1))
        prev=0
        for l,v in s.headings:
            if prev and v>prev+1: s.warn.append((l,"Heading level skipped: h%d -> h%d"%(prev,v)))
            prev=v
        for l,f in s.labels_for:
            if f not in s.ids: s.err.append((l,"<label for='%s'> points to no element"%f))
        lab={f for _,f in s.labels_for}
        for l,tag,t,i,aria in s.inputs:
            if not aria and not (i and i in lab): s.err.append((l,"<%s type=%s> has no label"%(tag,t)))
        for l,k,ids in s.refs:
            for i in ids:
                if i not in s.ids: s.err.append((l,"%s refers to missing id '%s'"%(k,i)))
        for l,h in s.links:
            if h.startswith(("http:","https:","mailto:","tel:","javascript:")): continue
            if h=="#": s.warn.append((l,"Placeholder link href=\"#\"")); continue
            path,_,frag=h.partition("#")
            if path:
                if not os.path.exists(os.path.join(folder,path.split("?")[0])): s.err.append((l,"Broken link: %s"%h))
        for l,f in [(l,h.split('#')[1]) for l,h in s.links if h.startswith('#') and len(h)>1]:
            if f not in s.ids: s.err.append((l,"Fragment #%s not found on this page"%f))

# ------------------------- CSS -------------------------
PROPS = set("""align-content align-items align-self all animation animation-delay animation-direction animation-duration animation-fill-mode animation-iteration-count animation-name animation-play-state animation-timing-function aspect-ratio backdrop-filter backface-visibility background background-attachment background-blend-mode background-clip background-color background-image background-origin background-position background-repeat background-size border border-bottom border-bottom-color border-bottom-left-radius border-bottom-right-radius border-bottom-style border-bottom-width border-collapse border-color border-image border-left border-left-color border-left-style border-left-width border-radius border-right border-right-color border-right-style border-right-width border-spacing border-style border-top border-top-color border-top-left-radius border-top-right-radius border-top-style border-top-width border-width bottom box-shadow box-sizing caption-side caret-color clear clip clip-path color column-count column-gap columns content counter-increment counter-reset cursor direction display empty-cells filter flex flex-basis flex-direction flex-flow flex-grow flex-shrink flex-wrap float font font-family font-feature-settings font-kerning font-size font-size-adjust font-stretch font-style font-variant font-weight gap grid grid-area grid-auto-columns grid-auto-flow grid-auto-rows grid-column grid-column-end grid-column-gap grid-column-start grid-gap grid-row grid-row-end grid-row-gap grid-row-start grid-template grid-template-areas grid-template-columns grid-template-rows height hyphens inset inset-block inset-inline isolation justify-content justify-items justify-self left letter-spacing line-height list-style list-style-image list-style-position list-style-type margin margin-block margin-bottom margin-inline margin-left margin-right margin-top max-height max-width min-height min-width mix-blend-mode object-fit object-position opacity order orphans outline outline-color outline-offset outline-style outline-width overflow overflow-wrap overflow-x overflow-y overscroll-behavior padding padding-block padding-bottom padding-inline padding-left padding-right padding-top page-break-after page-break-before page-break-inside perspective place-content place-items place-self pointer-events position quotes resize right row-gap scroll-behavior scroll-margin scroll-margin-top scroll-padding scroll-padding-top scroll-snap-align scroll-snap-type tab-size table-layout text-align text-align-last text-decoration text-decoration-color text-decoration-line text-decoration-style text-decoration-thickness text-indent text-overflow text-shadow text-transform text-underline-offset top touch-action transform transform-origin transform-style transition transition-delay transition-duration transition-property transition-timing-function unicode-bidi user-select vertical-align visibility white-space widows width will-change word-break word-spacing word-wrap writing-mode z-index accent-color color-scheme appearance text-wrap""".split())

def check_css(path):
    src=open(path,encoding="utf-8").read()
    err=[]; warn=[]
    nocom=re.sub(r"/\*.*?\*/",lambda m:"\n"*m.group(0).count("\n"),src,flags=re.S)
    if nocom.count("{")!=nocom.count("}"): err.append((0,"Unbalanced braces: %d '{' vs %d '}'"%(nocom.count("{"),nocom.count("}"))))
    if nocom.count("(")!=nocom.count(")"): err.append((0,"Unbalanced parentheses"))
    if nocom.count('"')%2: err.append((0,"Unbalanced double quotes"))
    if "/*" in nocom: err.append((0,"Unclosed comment"))
    line=1; depth=0; buf=""; decl_lines=[]
    # walk through declarations
    custom=set(re.findall(r"(--[\w-]+)\s*:",nocom)); used=set(re.findall(r"var\((--[\w-]+)",nocom))
    for u in used-custom: err.append((0,"var(%s) used but never defined"%u))
    blocks=re.finditer(r"([^{}]+)\{([^{}]*)\}",nocom)
    for m in blocks:
        sel=m.group(1).strip(); body=m.group(2)
        ln=nocom[:m.start(2)].count("\n")+1
        if sel.startswith("@") and not sel.startswith(("@font-face","@keyframes","@page")): 
            pass
        seen={}
        for d in [x for x in re.split(r";(?![^(]*\))",body) if x.strip()]:
            if ":" not in d: err.append((ln,"Declaration without ':' -> %s"%d.strip()[:50])); continue
            p,v=d.split(":",1); p=p.strip().lower(); v=v.strip()
            if not p.startswith("--"):
                if p.startswith("-"): warn.append((ln,"Unknown vendor extension %s"%p))
                elif p not in PROPS and not re.fullmatch(r"\d+%|from|to",p): err.append((ln,"Unknown property '%s'"%p))
            if v=="": err.append((ln,"Empty value for %s"%p))
            if re.search(r"(?<![\w.#])\.\d*\.\d",v): err.append((ln,"Bad number in %s"%p))
            if p in("color","background-color") and re.fullmatch(r"#[0-9a-fA-F]+",v) and len(v) not in(4,5,7,9): err.append((ln,"Bad hex colour %s"%v))
            if v.count("(")!=v.count(")"): err.append((ln,"Unbalanced parentheses in %s"%p))
            if re.search(r"\d(px|em|rem|%)\w",v) : pass
            if p in seen and seen[p]!=v and not p.startswith("--"): warn.append((ln,"Property '%s' redeclared in the same rule"%p))
            seen[p]=v
    return err,warn

def main():
    folder=os.getcwd() if os.path.exists("index.html") else os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
    folder=os.path.abspath(folder); tot_e=tot_w=0
    print("HTML check (rules of the W3C Nu Markup Validator)\n"+"="*60)
    for f in sorted(glob.glob(os.path.join(folder,"*.html"))):
        c=Checker(os.path.basename(f)); c.feed(open(f,encoding="utf-8").read()); c.close(); c.finish(folder)
        print("%-14s errors: %-3d warnings: %d"%(os.path.basename(f),len(c.err),len(c.warn)))
        for l,m in sorted(c.err): print("   ERROR   line %-4s %s"%(l,m))
        for l,m in sorted(c.warn): print("   warning line %-4s %s"%(l,m))
        tot_e+=len(c.err); tot_w+=len(c.warn)
    print("\nCSS check (rules of the W3C CSS Validator)\n"+"="*60)
    for f in sorted(glob.glob(os.path.join(folder,"*.css"))):
        e,w=check_css(f)
        print("%-14s errors: %-3d warnings: %d"%(os.path.basename(f),len(e),len(w)))
        for l,m in e: print("   ERROR   line %-4s %s"%(l,m))
        for l,m in w: print("   warning line %-4s %s"%(l,m))
        tot_e+=len(e); tot_w+=len(w)
    print("\nTOTAL errors: %d   warnings: %d"%(tot_e,tot_w))
    return 1 if tot_e else 0
if __name__=="__main__": sys.exit(main())
