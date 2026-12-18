"""Generate the profile's activity card from public GitHub data only."""
from datetime import date, timedelta, datetime, timezone
from html.parser import HTMLParser
from json import loads
from pathlib import Path
from re import search
from urllib.request import Request, urlopen
from xml.etree.ElementTree import Element, SubElement, tostring

USER = 'niancapy'
ROOT = Path(__file__).resolve().parents[1]
PALETTE = ('#293a32', '#39654e', '#528660', '#7fa66e', '#e1bc7a')


def get(url, accept):
    req = Request(url, headers={'User-Agent': 'niancapy-profile-activity', 'Accept': accept})
    with urlopen(req, timeout=20) as response:
        return response.read().decode(), response.headers


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.levels = {}

    def handle_starttag(self, tag, attrs):
        if tag != 'td':
            return
        a = dict(attrs)
        if a.get('data-date') and a.get('data-level') in '0 1 2 3 4'.split():
            self.levels[date.fromisoformat(a['data-date'])] = int(a['data-level'])


def star_count(items, link):
    if not isinstance(items, list):
        raise ValueError('Unexpected starred repositories payload')
    if len(items) > 1:
        raise ValueError('Unexpected starred repositories page size')
    final = search(r'<([^>]+)>;\s*rel="last"', link)
    if not final and 'rel="next"' in link:
        raise ValueError('Missing final starred repositories page')
    if final:
        page = search(r'[?&]page=([0-9]+)', final.group(1))
        if not page:
            raise ValueError('Missing page number')
        return int(page.group(1))
    return len(items)


def render(profile, stars, levels, today):
    candidates = [day for day in levels if day <= today]
    if not candidates:
        raise ValueError('No public contribution calendar')
    end = max(candidates)
    if today - end > timedelta(days=3):
        raise ValueError('Public contribution calendar is stale')
    start = end - timedelta(days=(end.weekday() + 1) % 7 + 7 * 15)
    if sum(start <= d <= end for d in levels) < 100:
        raise ValueError('Incomplete public contribution calendar')
    svg = Element('svg', {'xmlns':'http://www.w3.org/2000/svg','width':'794','height':'205','viewBox':'0 0 794 205',
                          'role':'img','aria-labelledby':'title desc'})
    SubElement(svg,'title',{'id':'title'}).text = 'GitHub public profile and recent activity'
    SubElement(svg,'desc',{'id':'desc'}).text = (
        f"{profile['public_repos']} public repositories, {profile['followers']} followers, "
        f"{stars} starred repositories; 16 weeks of public contributions through {end.isoformat()}.")

    def shape(tag, **attrs):
        return SubElement(svg, tag, {k.replace('_','-'):str(v) for k,v in attrs.items()})

    def text(x, y, value, color='#e7efe8', size=15, align='start'):
        shape('text',x=x,y=y,fill=color,font_size=size,font_family='ui-monospace, Consolas, monospace',text_anchor=align).text = str(value)

    shape('rect',x=1,y=1,width=250,height=203,rx=10,fill='#eff4ef',stroke='#d1ddd2')
    shape('rect',x=265,y=1,width=528,height=203,rx=10,fill='#17231d',stroke='#3b4a41')
    text(20,35,'$ github-stats', '#315f48')
    for i,(name,value) in enumerate([('public_repos',profile['public_repos']),('followers',profile['followers']),('starred_repos',stars)]):
        text(20,70+30*i,name,'#506258',14)
        text(225,70+30*i,value,'#222b25',16,align='end')
    text(20,170,'PUBLIC DATA', '#315f48',11)
    text(286,35,'$ contributions --weeks 16', '#a3ccb0')
    for col in range(16):
        for row in range(7):
            day=start+timedelta(days=col*7+row)
            if day<=end and day in levels:
                shape('rect',x=286+col*18,y=54+row*15,width=13,height=11,rx=2,fill=PALETTE[levels[day]])
    text(593,78,'RECENT ACTIVITY', '#d6dfd7',13)
    text(593,103,f'{start:%m/%d} - {end:%m/%d}', '#efd299',13)
    for i,color in enumerate(PALETTE):
        shape('rect',x=593+i*23,y=123,width=17,height=17,rx=3,fill=color)
    text(286,181,end.isoformat(),'#a3ccb0',11)
    return tostring(svg,encoding='utf-8',xml_declaration=True)


def main():
    p,_=get(f'https://api.github.com/users/{USER}', 'application/vnd.github+json')
    repo_list,h=get(f'https://api.github.com/users/{USER}/starred?per_page=1', 'application/vnd.github+json')
    html,_=get(f'https://github.com/users/{USER}/contributions','text/html')
    calendar=Calendar()
    calendar.feed(html)
    svg=render(loads(p),star_count(loads(repo_list),h.get('Link','')),calendar.levels,datetime.now(timezone.utc).date())
    out=ROOT/'assets'/'github-activity.svg'
    temp=out.with_suffix('.svg.tmp')
    temp.write_bytes(svg)
    temp.replace(out)


if __name__ == '__main__':
    main()
