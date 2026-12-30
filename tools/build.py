"""Render the bilingual site and AI index with Python 3.8+. No network calls."""
from pathlib import Path
from html import escape as esc
import base64, json, os, re, sys
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[1]
site=json.loads((ROOT/'site.json').read_text(encoding='utf-8'))
origin=site['site']
github=site['repository']
if not re.fullmatch(r'https://github\.com/[\w-]+/nicktry-motion', github):
    raise ValueError('Use the actual public HTTPS repository URL.')
data=json.loads((ROOT/'motions/catalog.json').read_text(encoding='utf-8'))
def dump(o):
    return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def save(rel,body):
    path=ROOT/rel
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists() or path.read_text(encoding='utf-8')!=body:
        path.write_text(body,encoding='utf-8')
def groupkey(a):return a['categoryEn'].lower().replace(' ','-')
groups=defaultdict(list)
for a in data:
    groups[groupkey(a)].append(a)
    for path in ('clip','poster','video'):
        assert (ROOT/'motions'/a[path]).is_file(),a['id']
    for label in [a['title'],a['titleEn'],*[p[k] for p in a['parts'] for k in ['label','labelEn']]]:
        assert not re.search('[<>&"]',label),label
assert len(groups)==17 and len({a['id'] for a in data})==442
assert sum(len(a['parts']) for a in data)==440
save('motions/catalog.js','window.NICK_MOTIONS = '+dump(data)+';\n')
save('motions/code-license.txt',(ROOT/'LICENSE.txt').read_text(encoding='utf-8'))
# Render the same plain-language asset terms in the repository and on both sites.
asset_text=(ROOT/'ASSETS.md').read_text(encoding='utf-8').strip()
languages=re.split(r'(?m)^# ',asset_text)[1:]
assert len(languages)==2 and languages[1].startswith('Nicktry Motion')
def asset_page(cn):
    lines=languages[0 if cn else 1].strip().split('\n\n')
    parts=[f'<h1>{esc(lines[0])}</h1>',f'<p class="terms-summary"><strong>{esc(lines[1])}</strong></p>']
    for line in lines[2:]:
        if line.startswith('## '):
            if len(parts)>2: parts.append('</section>')
            parts.append(f'<section><h2>{esc(line[3:])}</h2>')
        else:
            parts.append(f'<p>{esc(line)}</p>')
    return ''.join(parts)+'</section>'
lookup={'name':'Nicktry Motion · 尼可动作库','slug':'nicktry-motion','schemaVersion':1,
        'catalog':'catalog.json','assetRoot':'./','repository':github,'aiGenerated':True,'origins':{'DB-':'Doubao','JM-':'Jimeng AI'},'paths':'Resolve all relative URLs against this manifest. In a local checkout use motions/ as the base.',
        'range':'24 fps. [start,end), zero-based. ID@NN uses a part of the parent WebM. Use libvpx-vp9 to decode alpha.',
        'assetTerms':{'zh':'../zh/motions/terms/index.html','en':'terms/index.html'},
        'codeLicense':{'id':'MIT','path':'code-license.txt','scope':'Original software and technical documentation only'},
        'motions':442,'parts':440,'categories':[]}
for k,actions in groups.items():
    name='data/'+k+'.json'
    lookup['categories'].append(dict(en=actions[0]['categoryEn'],zh=actions[0]['category'],count=len(actions),path=name))
    save('motions/'+name,dump(dict(base='../',assetTerms=lookup['assetTerms'],motions=actions)))
save('motions/manifest.json',dump(lookup))
# Static HTML is the crawlable version. The library adds instant, local search on top.
def slug(page,cn):
    return ('zh/' if cn else '')+'motions/'+('' if page=='home' else page+'/')
def url(page,cn):return origin+'/'+slug(page,cn)
def embed(filename, mime):
    raw=(ROOT/'motions'/filename).read_bytes()
    return 'data:'+mime+';base64,'+base64.b64encode(raw).decode('ascii')

# A cold visitor should see the controls before any secondary network request.
css=(ROOT/'motions/style.css').read_text(encoding='utf-8')
icons=(ROOT/'motions/icons.js').read_text(encoding='utf-8')
application=(ROOT/'motions/app.js').read_text(encoding='utf-8')
logo=embed('icon.svg','image/svg+xml')
assert '</script' not in (application+icons).lower() and '</style' not in css.lower()

def embedded_catalog(page,cn):
    if page=='library':
        # Search needs both sets of keywords. Keep the public JSON endpoints intact.
        return 'window.NICK_MOTIONS='+dump(data)+';'
    # Every page can open the list, including entries selected on another page.
    # Keep all IDs, labels and timing, skipping search-only metadata.
    rows=[]
    def label(item,key):
        return item[key if cn else key+'En']
    for a in data:
        assert all(a[k]==v for k,v in [('clip','clips/'+a['id']+'.webm'),
                                      ('poster','posters/'+a['id']+'.webp'),
                                      ('video','previews/'+a['id']+'.mp4')])
        parts=[[p['id'].split('@')[1],label(p,'label'),p['start'],p['end']] for p in a['parts']]
        rows.append([a['id'],label(a,'title'),label(a,'outfit'),label(a,'shot'),a['frames'],a['fps'],parts])
    return 'window.NICK_COMPACT='+dump(rows)+';'

def page_html(page,cn):
    def t(c,e):return c if cn else e
    loc=slug(page,cn)
    def ref(rel):return os.path.relpath(rel,loc).replace(os.sep,'/')
    def link(name,language=cn):return ref(slug(name,language)+'index.html')
    root=ref('motions/index.html')[:-10] or './'
    brand=t('尼可动作库','Nicktry Motion')
    lang=t('zh-CN','en')
    demo='story'+t('','-en')
    hero_poster=embed('demo/'+demo+'-lite.webp','image/webp') if page=='home' else ''
    title,desc={
    'terms':(t('素材使用许可与代码许可 · 尼可动作库','Asset and software licenses · Nicktry Motion'),t('个人视频、广告和客户成片可免费使用尼可动作。整库转售须另行授权。代码采用 MIT 许可。','Use motions for free in personal videos, ads and client work. Resale of the library requires separate permission. Code uses the MIT license.')),
    'home':(t('尼可动作库 Nicktry Motion · 442 个 AI 视频剪辑动效','Nicktry Motion · 442 transparent video reactions for AI editing'),t('搜 nicktry-motion，选口播表情与手势，一次复制 AI 剪辑提示词。可安装 Skill 离线检索，也可以用绿幕教程制作自己的数字角色。','Search nicktry-motion for 442 transparent reactions. Pick gestures, copy a prompt for your AI video editor or build a character from green-screen footage.')),
    'library':(t('查找口播动效与选段 · 尼可动作库','Find a reaction or gesture · Nicktry Motion'),t('按台词情绪、动作名或编号检索 442 个透明视频和 440 个片段。自由排列动作清单，复制带精确帧范围和素材路径的提示词。','Search 442 transparent videos and 440 segments by emotion, gesture or ID. Order the clips and copy a prompt with source frame ranges.')),
    'create':(t('从绿幕制作自己的数字角色 · 尼可动作库','Make your own animated character · Nicktry Motion'),t('从角色图到绿幕视频，再到透明 WebM。下载练习素材，复制动作提示词和 FFmpeg 抠像命令。','Turn a character reference into a green-screen clip and then a transparent WebM. Try the sample, motion prompt and FFmpeg command.')),
    'directory':(t('完整动作索引与 AI 读取方式 · 尼可动作库','Full motion index and AI access · Nicktry Motion'),t('17 类 442 个动作与 440 个选段的静态目录，含编号、帧范围、透明文件和 JSON 索引。','Browse a text index of 17 categories, 442 motions and 440 segments, with IDs, frame ranges, WebM files and machine-readable JSON.')),
    }[page]
    def ghlink(text='GitHub'):
        return f'<a class="inline gh" href="{github}">{text} <i data-icon="ArrowUpRight"></i></a>'
    def nav(p,title):
        current=' aria-current="page"' if page==p else ''
        tag=' id="browse"' if p=='library' else ''
        return f'<a data-route href="{link(p)}"{current}{tag}>{title}</a>'
    def cpy(id,txt,label=None):
        s=label or t('复制','Copy')
        return f'<div class="snippet"><code id="{id}">{esc(txt)}</code><button data-copy="{id}" aria-label="{s}"><i data-icon="Copy"></i>{s}</button></div>'
    def install():
        src=t('请从下面的 GitHub 仓库下载到新目录，先检查安装脚本。','Download this repository into a new directory and inspect the installer.')+'\n'+github+'\n'
        ask=src+t('在项目目录根据当前工具执行 python3 install.py --target codex 或 python3 install.py --target claude，只装对应的一份，不覆盖已有文件。安装后查找“闭眼心疼”，告诉我选段编号和帧范围。','In the repository folder, run python3 install.py --target codex for Codex or python3 install.py --target claude for Claude Code. Install only for the current editor. Leave existing files intact. Look up “wince with eyes closed” and return its ID and frame range.')

        return f"""<section class="tutorial" id="install">
          <div class="section-head"><h2>{t('让 AI 自己找动作','Let your AI editor pick the clips')}</h2>{ghlink()}</div>
          <p>{t('把这段话发给能执行本机命令的 Codex 或 Claude Code。','Send this to Codex or Claude Code with local command access.')}</p>
          {cpy('ask',ask,t('复制给 AI 安装','Copy for AI'))}
          <div class="resource"><a class="inline" href="{github}/archive/refs/heads/main.zip"><i data-icon="Download"></i>{t('下载完整 ZIP','Download ZIP')}</a><a class="inline" href="{github}/blob/main/SKILL.md">{t('查看 Skill 说明','Read SKILL.md')}</a></div>
          <h3 class="manual-title">{t('自己用终端安装','Install from a terminal')}</h3>
          <p>{t('解压项目 ZIP，在含 install.py 的目录打开终端。按工具选一条命令，需 Python 3.8 或更高版本。','Extract the project ZIP. In the folder containing install.py, run one command for your editor. Requires Python 3.8 or newer.')}</p>
          <div class="commands"><div><h3>Codex</h3>{cpy('codex','python3 install.py --target codex')}</div>
          <div><h3>Claude Code</h3>{cpy('claude','python3 install.py --target claude')}</div></div>
          <p class="minor">{t('安装到当前用户目录，含约 146 MiB 透明素材。已有同名 Skill 时停止。开新会话，把原片交给能剪视频的 AI，试试这句。','Installs about 146 MiB of transparent clips for the current user. Stops if the skill already exists. Start a new session in a video-capable editor, share a clip and try this prompt.')}</p>
          {cpy('skillprompt',t('用 nicktry-motion 找「闭眼心疼」。说到“直到我看到账单”时把它放在右下角，避开字幕，保留原声，另存一版预览。','Use nicktry-motion to find “wince with eyes closed”. When I say “until I saw the bill”, put it at bottom right. Keep captions clear and audio intact. Save a new preview.'))}
        </section>"""
    def recipe():
        return f"""<div class="demo-trio"><video id="recipe" playsinline muted controls loop preload="none" data-poster="{root}demo/create-lite.webp" data-src="{root}demo/create-lite.mp4" aria-label="{t('同一取框动作的三个处理阶段','Three stages of the framing gesture')}"></video>
          <div><b>{t('绿幕原片','Green screen')}</b><b>{t('抠像预览','Alpha preview')}</b><b>{t('成片效果','Final look')}</b></div></div>"""
    other=t('EN','中文')
    opts=f'<a id="language" data-route lang="{t("en","zh-CN")}" href="{link(page,not cn)}">{other}</a>'
    header=f"""<header><div class="wrap bar"><a data-route href="{link('home')}" class="brand"><img width="35" height="35" src="{logo}" alt="">{brand}</a>
    <nav>{nav('home',t('首页','Home'))}{nav('library',t('动作库','Library'))}{nav('create',t('制作角色','Create'))}<a data-route class="learn" href="{link('home')}#install">{t('安装 Skill','Install skill')}</a></nav>
    <div class="right">{ghlink()}{opts}<button id="tray"><i data-icon="ClipboardList"></i>{t('清单','List')}<span id="n">0</span></button></div></div></header>"""
    terms_link=f'<a class="inline" data-route href="{link("terms")}">{t("使用许可","Licenses")}</a>'
    footer=f"""<footer><div class="wrap"><strong>{brand}</strong><span>nicktry-motion</span>{terms_link}
    <a class="inline" data-route href="{link('directory')}">{t('动作索引','Index')}</a>{ghlink()}<a class="inline" href="{origin+t('/zh/','/')}">Nicktry.com <i data-icon="ArrowUpRight"></i></a></div><p class="wrap disclosure">{t('人物动作由豆包和即梦 AI 辅助生成，经筛选与抠像处理。发布视频时，请按平台要求标明 AI 生成内容。','AI-generated with Doubao and Jimeng, then curated and keyed. Disclose AI-generated content as required when publishing.')}</p></footer>"""
    if page=='terms':
        body=f"""<main class="wrap editorial terms">
        <div class="eyebrow"><i data-icon="BookOpen"></i>Nicktry Motion · {t('使用许可','Licenses')}</div>
        {asset_page(cn)}
        <div class="resource"><a class="inline" href="{root}code-license.txt">{t('代码许可 · MIT','Software · MIT')}</a>
        <a class="inline" href="{root}lucide-license.txt">{t('图标许可 · Lucide','Icons · Lucide')}</a>
        <a data-route class="inline" href="{link('library')}">{t('去选动作','Pick a motion')} <i data-icon="ArrowRight"></i></a></div></main>"""
    elif page=='home':
        body=f"""<main class="wrap">
        <section class="hero">
          <div class="intro">
            <div class="eyebrow"><i data-icon="Clapperboard"></i>{t('442 个透明动作','442 transparent motions')} <span>·</span> {t('440 个选段','440 segments')}</div>
            <h1>{t('给你的口播，<br>加点<em>小动作</em>。','Say it with<br><em>a little motion.</em>')}</h1>
            <p>{t('挑几个动作，把提示词交给 AI 剪辑。<br>想让自己出镜？用一张图做专属角色。','Pick a reaction and copy a prompt for your AI editor. Or bring your own character to life.')}</p>
            <div class="calls"><a data-route class="primary" href="{link('library')}">{t('直接选动作','Pick a motion')}<i data-icon="ArrowRight"></i></a>
            <a data-route class="secondary" href="{link('create')}"><i data-icon="WandSparkles"></i>{t('制作自己的角色','Make a character')}</a></div>
            <div class="quickline"><button id="quick" class="text-action"><i data-icon="Copy"></i>{t('复制样片提示词','Copy demo prompt')}</button><a href="#install">{t('安装 Skill','Install skill')} <i data-icon="ArrowDown"></i></a></div>
          </div>
          <figure class="reel">
            <div class="film"><video id="story" muted playsinline loop preload="none" poster="{hero_poster}" data-src="{root}demo/{demo}-lite.mp4" aria-label="{t('取框时以为一遍过，发现没按录制，举拳开始第 38 遍。','One perfect take, until the actor notices the camera was off. Take 38!')}"></video><button id="toggle" aria-label="{t('播放','Play')}"><i data-icon="Play"></i></button><div class="clock">00:07.5</div></div>
            <figcaption id="chapters">{''.join(f'<button data-seek="{i*2.5:g}"><b>0{i+1}</b>{s}</button>' for i,s in enumerate(t(['导演取框','惊讶抱头','举拳跳起'],['Frame it','Oh no!','Jump up'])))}</figcaption>
          </figure>
        </section>
        <section id="featured"><div class="section-head"><h2>{t('招牌动作','Signature moves')}</h2>
          <a class="inline" data-route href="{link('library')}">{t('全部 442 个动作','See all 442')}<i data-icon="ArrowRight"></i></a></div>
          <div class="grid picks" id="cards"></div>
        </section>
        <section class="guide" id="guide">
           <h2>{t('先试一句口播','Start with a line of dialogue')}</h2>
           <ol><li><b>01</b><h3>{t('找个反应','Find a reaction')}</h3><p>{t('说到“直到我看到账单”，搜「闭眼心疼」，点开最后 3 秒。','For “until I saw the bill”, search for “wince with eyes closed” and play the last three seconds.')}</p></li>
           <li><b>02</b><h3>{t('选进清单','Build a list')}</h3><p>{t('点加号选动作，打开清单调整顺序。一次复制整组提示词和准确帧范围。','Tap plus, open your list and reorder the clips. Copy all IDs and frame ranges in one prompt.')}</p></li>
           <li><b>03</b><h3>{t('交给 AI','Hand off to AI')}</h3><p>{t('给能访问素材的 AI 提供原片和提示词。也可安装 Skill，直接描述想要的效果。','Give your editor the source video, the prompt and access to the clips. Install the skill for natural language search.')}</p></li></ol>
           <a class="inline" data-route href="{link('library')}?q={t('闭眼心疼','wince%20with%20eyes%20closed')}">{t('试搜「闭眼心疼」','Find the wince')} <i data-icon="ArrowRight"></i></a></section>
        <p class="license-note">{t('个人视频、广告和客户成片均可免费使用。整库转售须另行授权。','Free for personal videos, ads and client work. Reselling the library requires separate permission.')} {terms_link}</p>
        {install()}
        <section class="tutorial"><div class="section-head"><h2>{t('用你的角色演一遍','Put your character in the scene')}</h2><a class="inline" data-route href="{link('create')}">{t('看教程','See how')} <i data-icon="ArrowRight"></i></a></div>
        {recipe()}</section>
        <section class="discovery"><div><h2>{t('从视频找到这里？','Saw the video?')}</h2><p>{t('在 GitHub 搜这个名字，找到尼可动作库。','Search GitHub for this exact name.')}</p></div>{cpy('searchword','nicktry-motion',t('复制搜索词','Copy name'))}{ghlink()}</section>
        </main>"""
    elif page=='library':
        body=f"""<main class="wrap catalog">
          <div class="find"><h1>{t('找个动作','Find a motion')}</h1>
            <label class="search"><i data-icon="Search"></i><input type="search" id="query" placeholder="{t('搜索动作、情绪或编号，如「比心」','Try a reaction, gesture or ID')}" aria-label="{t('搜索动作或选段','Find a motion or segment')}" autocomplete="off" spellcheck="false"><kbd>/</kbd></label>
          </div>
          <div class="options"><nav id="filters" aria-label="{t('动作分类','Categories')}"></nav><label class="select"><span id="moreLabel">{t('更多分类','More')}</span><i data-icon="ChevronDown"></i><select id="moreCategories" aria-label="{t('更多分类','More categories')}"></select></label></div>
          <div class="results"><span id="total" role="status"></span><button class="inline" id="reset" hidden>{t('清除筛选','Reset filters')} <i data-icon="X"></i></button></div>
          <div class="grid" id="cards"></div>
          <div id="empty" hidden><h2>{t('没找到这个动作','No matches')}</h2><p>{t('换个短词，比如「手机」「开心」或「摊手」。','Try a shorter term such as phone, smile or shrug.')}</p><button class="secondary" id="showAll">{t('查看全部动作','Show all motions')}</button></div>
          <button id="more" class="secondary">{t('加载更多','Show more')}</button>
          <div class="resource"><a class="inline" data-route href="{link('directory')}">{t('浏览 17 类动作与编号','Browse all 17 categories')} <i data-icon="ArrowRight"></i></a><a class="inline" data-route href="{link('home')}#install">{t('让 AI 直接检索','Search with AI')}</a></div>
        </main>"""

    elif page=='create':
        prompt=t('用我提供的角色参考图做一段 5 秒无声动画。人物半身正面，双手抬起比出取景框，眨眼，放下手回到起始姿势。固定机位，纯绿色背景，光线均匀，无阴影、文字和其他人物。保持脸型和衣服一致，双手全程在画面内。','Animate my reference character for five silent seconds. In a waist-up front view, raise both hands to frame a shot, wink, then return to the start. Keep the camera still. Use flat, evenly lit pure green, no shadows, text or other people. Keep both hands in frame and preserve the face and outfit.')
        cmd="ffmpeg -n -i green.mp4 -vf \"format=yuv444p,chromakey=0x00FF00:0.115:0.12,format=rgba,despill=green,format=yuva420p\" -an -c:v libvpx-vp9 -auto-alt-ref 0 -b:v 0 -crf 19 -pix_fmt yuva420p keyed.webm"
        usage=t('用 keyed.webm 作为透明叠加层。在我说到“准备开拍”时让角色从画面右下角做出取框动作，避开字幕，保留原声。FFmpeg 读取时在这个输入的 -i 前指定 -c:v libvpx-vp9。另存预览，不覆盖原片。','Use keyed.webm as a transparent overlay when I say “ready to roll”. Place the gesture at bottom right, clear of captions, and preserve audio. In FFmpeg put -c:v libvpx-vp9 before the WebM input -i. Save a separate preview.')
        body=f"""<main class="wrap editorial"><div class="eyebrow"><i data-icon="WandSparkles"></i>{t('角色制作教程','Character tutorial')}</div>
          <h1>{t('让你的角色动起来','Bring your character to life')}</h1>
          <p>{t('用一张有权使用的角色图，做一个能叠进视频的透明动作。没有原图也可以从第二步开始练习。','Start with a character image you have permission to use. You can also jump to step two and try our sample.')}</p>
          {recipe()}
          <p class="minor">{t('示范用「导演取框」回填纯绿后再抠像。中间的棋盘格只用于显示透明区域。','The demo adds green behind “Frame the shot” and keys it out again. The checkerboard shows transparency.')}</p>
          <section><h2>{t('01　让角色做一个动作','01　Animate a single gesture')}</h2>
          <p>{t('把参考图和下面的提示词交给支持图生视频的工具。先试 5 秒，检查脸、手和袖口。角色穿绿色衣服时，换用与衣服反差大的背景，并相应调整下一步的抠像颜色。','Give an image-to-video tool your character and this prompt. Check the face, hands and sleeves. If the outfit is green, choose a different background and change the key color in step two.')}</p>
          {cpy('make',prompt,t('复制提示词','Copy prompt'))}</section>
          <section><h2>{t('02　把绿幕变透明','02　Remove the green background')}</h2>
          <p>{t('将绿幕原片命名为 green.mp4，或先下载练习视频。在同一目录里运行下方命令，需要支持 libvpx-vp9 的 FFmpeg。','Name your video green.mp4 or download the sample. Run the command in the same folder with an FFmpeg build that includes libvpx-vp9.')}</p>
          <div class="resource"><a class="inline" href="{root}demo/green.mp4" download="green.mp4"><i data-icon="Download"></i>{t('下载练习绿幕','Download sample')}</a>
          <a class="inline" href="{root}clips/DB-IP04-1.webm" download><i data-icon="Download"></i>{t('对照透明原件','Compare original WebM')}</a></div>
          {cpy('keying',cmd,t('复制命令','Copy command'))}
          <p class="minor">{t('输出 keyed.webm。如果出现绿边或手指缺损，先根据原片取色，再微调 0.115 的相似度和 0.12 的混合度。这组数值只针对示例。','The output is keyed.webm. For green edges or missing fingers, sample the actual green and adjust similarity (0.115) and blend (0.12). These settings fit the sample.')}</p></section>
          <section><h2>{t('03　放进自己的视频','03　Use it in your video')}</h2><p>{t('把透明文件、口播原片和这段话交给能读取文件并剪辑视频的 AI。换掉引号里的台词，就能对齐你自己的镜头。','Give the transparent WebM, source footage and prompt to a video-capable AI editor. Replace the quoted line with your own.')}</p>
          {cpy('use',usage,t('复制剪辑提示词','Copy edit prompt'))}</section>
          <div class="resource"><a class="inline" data-route href="{link('library')}">{t('也可以直接选现成动作','Browse ready-made motions')} <i data-icon="ArrowRight"></i></a>{ghlink()}</div></main>"""
    elif page=='directory':
        sections=[]; anchors=[]
        for k,actions in groups.items():
            label=actions[0][t('category','categoryEn')]
            anchors.append(f'<a href="#{k}">{label} <small>{len(actions)}</small></a>')
            rows=[]
            for a in actions:
                name=esc(a[t('title','titleEn')])
                code=a['id']
                def lookup_tag(key,name):return f'<a data-route href="{link("library")}?q={key}">{name} <code>{key}</code></a>'
                parts=''.join(f'<div id="{p["id"]}">{lookup_tag(p["id"],esc(p[t("label","labelEn")]))} <small>[{p["start"]}, {p["end"]})</small></div>' for p in a['parts'])
                rows.append(f'<li id="{code}"><div>{lookup_tag(code,name)}{parts}</div><a href="{root+a["clip"]}" download>WebM <i data-icon="Download"></i></a></li>')
            sections.append(f'<section id="{k}"><div class="section-head"><h2>{label}</h2><a class="inline" href="{root}data/{k}.json">JSON</a></div><ul>{"".join(rows)}</ul><a class="inline" href="#first">{t("回到分类","Categories")} ↑</a></section>')
        body=f"""<main class="wrap editorial directory" id="first"><h1>{t('完整动作索引','Motion index')}</h1><p>{t('17 类，442 个完整动作，440 个选段。每条源片 5 秒，24 帧/秒。方括号表示包含起始帧，圆括号表示不含结束帧。点击名字查看动作，编号可直接交给 AI。','17 categories, 442 motions and 440 segments. Every clip is five seconds at 24 fps. Ranges start at zero and exclude the end frame. Click a name to preview or give the ID to your AI editor.')}</p>
        <div class="resource"><a class="inline" href="{root}manifest.json">{t('给 AI 的分类入口','AI manifest')}</a><a class="inline" href="{root}catalog.json">{t('完整 JSON','Full JSON')}</a><a data-route class="inline" href="{link('home')}#install">{t('安装 Skill','Install skill')}</a></div>
        <p class="minor">{t('个人和商业成片免费使用，整库转售另需授权。','Free for personal and commercial videos. Library resale requires separate permission.')} {terms_link}</p>
        <nav class="topics">{''.join(anchors)}</nav>{''.join(sections)}</main>"""
    else:
        raise ValueError(page)
    canonical=url(page,cn)
    obj={'@context':'https://schema.org','@type':{'home':'WebPage','create':'TechArticle','library':'CollectionPage','directory':'Dataset','terms':'WebPage'}[page],'inLanguage':lang,'url':canonical,'name':title,'description':desc,'creator':{'@type':'Person','name':'Nick Try','url':origin+'/'}}
    if page in ('directory','library'):
        obj['license']=url('terms',cn)
    if page=='directory':
        obj.update(distribution={'@type':'DataDownload','encodingFormat':'application/json','contentUrl':origin+'/motions/catalog.json'},keywords=['nicktry-motion','transparent WebM','AI 视频剪辑','video editing','character animation'])
    if page=='home':
        obj['mainEntity']={'@type':'SoftwareApplication','name':'Nicktry Motion','alternateName':'尼可动作库','applicationCategory':'MultimediaApplication','operatingSystem':'Web','url':canonical}
        if github:obj['mainEntity']['sameAs']=github
    image=origin+'/motions/demo/'+('create' if page=='create' else demo)+'.jpg'
    head=f"""<link rel="canonical" href="{canonical}">
    <link rel="alternate" hreflang="zh-CN" href="{url(page,True)}">
    <link rel="alternate" hreflang="en" href="{url(page,False)}">
    <link rel="alternate" hreflang="x-default" href="{url(page,False)}">
    <link rel="alternate" type="application/json" href="{root}manifest.json" title="Nicktry Motion AI manifest">
    <meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
    <meta property="og:url" content="{canonical}"><meta property="og:image" content="{image}"><meta property="og:type" content="website">
    <script type="application/ld+json">{dump(obj)}</script>"""
    return f"""<!doctype html><html lang="{lang}"><head>
    <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
    {head}
    <link rel="icon" href="{logo}"><style>{css}</style>
    </head><body data-page="{page}" data-assets="{root}">{header}{body}{footer}
    <script>{icons}
    {embedded_catalog(page,cn)}
    {application}
    </script></body></html>"""
pages=['home','library','create','directory','terms']
for cn in (True,False):
    for p in pages:
        save(slug(p,cn)+'index.html',page_html(p,cn))
links='\n'.join('  <url><loc>'+url(p,cn)+'</loc></url>' for p in pages for cn in [False,True])
save('motions/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+links+'\n</urlset>\n')
for lang,name in [('zh','README.md'),('en','README.en.md')]:
    source=ROOT/'tools'/(name+'.in')
    if source.exists():
        cn=lang=='zh'
        nav=('[在线选动作]('+url('library',True)+') · [制作角色]('+url('create',True)+') · [首页]('+url('home',True)+') · ' if cn else '[Pick a motion]('+url('library',False)+') · [Create]('+url('create',False)+') · [Home]('+url('home',False)+') · ')
        nav+=('[动作索引]('+url('directory',cn)+') · ' if cn else '[Motion index]('+url('directory',cn)+') · ')
        nav+=('[使用许可]('+url('terms',cn)+') · ' if cn else '[Terms]('+url('terms',cn)+') · ')
        save(name,source.read_text(encoding='utf8').replace('{{online}}',nav if site['routesLive'] else ''))
print('Built 10 public pages, 17 topic indexes, 442 clips and 440 segments.')
