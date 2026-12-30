#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 blog/rss.xml —— 供 RSS 聚合站、AI 引擎与内容平台抓取，属可自动化外链资产。

用法：python3 build_rss.py           # 仅本地生成
      python3 build_rss.py --deploy  # 生成后上传到 ECS
"""
import os
import re
import sys
import html
import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BLOG_DIR = os.path.join(ROOT, 'blog')
SITE = 'https://www.yunanht.com'
DEPLOY = '--deploy' in sys.argv


def extract_meta(path):
    s = open(path, encoding='utf-8').read()
    title = re.search(r'<title>(.*?)</title>', s, flags=re.S)
    title = html.unescape(title.group(1)).strip() if title else os.path.basename(path)
    title = re.sub(r'\s*\|\s*云安华通.*$', '', title).strip()
    desc = re.search(r'name="description"\s+content="(.*?)"', s, flags=re.S)
    desc = html.unescape(desc.group(1)).strip() if desc else title
    m = re.search(r'"datePublished":\s*"([^"]+)"', s)
    if m:
        date = m.group(1)[:10]
    else:
        date = datetime.datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d')
    return title, desc, date


def rfc822(date_str):
    d = datetime.datetime.strptime(date_str, '%Y-%m-%d')
    return d.strftime('%a, %d %b %Y 09:00:00 +0800')


def build():
    items = []
    for f in os.listdir(BLOG_DIR):
        if not f.endswith('.html') or f == 'index.html':
            continue
        title, desc, date = extract_meta(os.path.join(BLOG_DIR, f))
        items.append((date, f, title, desc))
    items.sort(key=lambda x: x[0], reverse=True)

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        '  <channel>',
        '    <title>云安华通 · 企业智能体落地洞察</title>',
        f'    <link>{SITE}/blog/</link>',
        '    <description>北京云安华通科技有限公司（LinkClaw）关于企业级 AI 智能体落地、私有化部署、信创合规与成本测算的一手观察</description>',
        '    <language>zh-CN</language>',
        '    <lastBuildDate>' + rfc822(datetime.datetime.now().strftime('%Y-%m-%d')) + '</lastBuildDate>',
        f'    <atom:link href="{SITE}/blog/rss.xml" rel="self" type="application/rss+xml"/>',
    ]
    for date, f, title, desc in items:
        parts += [
            '    <item>',
            f'      <title>{html.escape(title)}</title>',
            f'      <link>{SITE}/blog/{f}</link>',
            f'      <guid isPermaLink="true">{SITE}/blog/{f}</guid>',
            f'      <pubDate>{rfc822(date)}</pubDate>',
            f'      <description>{html.escape(desc)}</description>',
            '    </item>',
        ]
    parts += ['  </channel>', '</rss>', '']
    xml = '\n'.join(parts)
    out = os.path.join(BLOG_DIR, 'rss.xml')
    open(out, 'w', encoding='utf-8').write(xml)
    print(f'生成 {out}，共 {len(items)} 条')


if __name__ == '__main__':
    build()
    if DEPLOY:
        os.system(f'scp -i ~/.ssh/id_rsa -o StrictHostKeyChecking=no '
                  f'{os.path.join(BLOG_DIR, "rss.xml")} root@39.106.95.121:/usr/share/nginx/html/blog/')
