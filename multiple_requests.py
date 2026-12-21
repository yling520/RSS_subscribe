from curl_cffi import requests as creq
from feedgen.feed import FeedGenerator
from datetime import datetime, timezone
import os
import time
import random
import re
import json
import base64
import hashlib
import hmac
import math
import uuid
import urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, 'output')
os.makedirs(OUTPUT_DIR, exist_ok=True)

UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36')
MIXIN_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
    33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
    61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
    36, 20, 34, 44, 52,
]


def _sanitize(s):
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', str(s))


def _random_hex(n):
    return ''.join(format(int(16 * random.random()), 'X') for _ in range(n)).rjust(n, '0')


def _random_uuid():
    now = int(time.time() * 1000)
    return (f'{_random_hex(8)}-{_random_hex(4)}-{_random_hex(4)}-'
            f'{_random_hex(4)}-{_random_hex(12)}{now % 100000:05d}infoc')


def _random_lsid():
    return f'{_random_hex(8)}_{int(time.time() * 1000):X}'


def _gauss_int(mean, std):
    u1 = random.random()
    u2 = random.random()
    z0 = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    return round(z0 * std + mean)


def _wh(width, height):
    seed = random.randint(0, 513)
    return [2 * width + 2 * height + 3 * seed, 4 * width - height + seed, seed]


def _of(top, left):
    seed = random.randint(0, 513)
    return [3 * top + 2 * left + seed, 4 * top - 4 * left + 2 * seed, seed]


def _b64_class(name):
    return base64.b64encode(name.encode()).decode()[:-2]


def _dm_params():
    x = max(_gauss_int(1245, 5), 0)
    y = max(_gauss_int(1285, 5), 0)
    dm_list = json.dumps([{
        'x': 3 * x + 2 * y,
        'y': 4 * x - 5 * y,
        'z': 0,
        'timestamp': max(_gauss_int(30, 5), 0),
        'type': 0,
    }], separators=(',', ':'))
    p1 = _wh(274, 601)
    s1 = _of(134, 30)
    p2 = _wh(332, 64)
    s2 = _of(1101, 338)
    inter = {
        'ds': [
            {'t': 2, 'c': _b64_class('clearfix g-search search-container'),
             'p': [p1[0], p1[2], p1[1]], 's': [s1[2], s1[0], s1[1]]},
            {'t': 2, 'c': _b64_class('wrapper'),
             'p': [p2[0], p2[2], p2[1]], 's': [s2[2], s2[0], s2[1]]},
        ],
        'wh': _wh(1245, 1285),
        'of': _of(0, 0),
    }
    no_webgl = base64.b64encode(b'no webgl').decode()[:-2]
    return {
        'dm_img_list': dm_list,
        'dm_img_str': no_webgl,
        'dm_cover_img_str': no_webgl,
        'dm_img_inter': json.dumps(inter, separators=(',', ':')),
    }


class BiliClient:
    def __init__(self):
        self.session = creq.Session(impersonate='chrome')
        self.cookies = {}
        self.mixin_key = ''
        self.refresh()

    def refresh(self):
        for attempt in range(5):
            try:
                r = self.session.get(
                    'https://api.bilibili.com/x/frontend/finger/spi',
                    headers={'Referer': 'https://www.bilibili.com/'}, timeout=15)
                j = r.json()
                if j.get('code') != 0:
                    raise RuntimeError(f'spi code {j.get("code")}')
                b3 = j['data']['b_3']
                b4 = j['data']['b_4']
                now = int(time.time())
                cookies = {
                    'buvid3': b3,
                    'buvid4': b4,
                    'b_nut': str(now),
                    '_uuid': _random_uuid(),
                    'b_lsid': _random_lsid(),
                    'buvid_fp': uuid.uuid4().hex,
                }
                try:
                    hexsign = hmac.new(
                        b'XgwSnGZ1p', f'ts{now}'.encode(), hashlib.sha256).hexdigest()
                    tr = self.session.post(
                        f'https://api.bilibili.com/bapis/bilibili.api.ticket.v1.Ticket/GenWebTicket'
                        f'?key_id=ec02&hexsign={hexsign}&context[ts]={now}&csrf=',
                        headers={'Referer': 'https://www.bilibili.com/'},
                        cookies=cookies, timeout=15)
                    tj = tr.json()
                    if tj.get('code') == 0:
                        data = tj['data']
                        cookies['bili_ticket'] = data['ticket']
                        cookies['bili_ticket_expires'] = str(
                            int(data['created_at']) + int(data['ttl']))
                except Exception:
                    pass
                nav = self.session.get(
                    'https://api.bilibili.com/x/web-interface/nav',
                    headers={'User-Agent': UA, 'Referer': 'https://www.bilibili.com/'},
                    cookies=cookies, timeout=15).json()
                img_url = nav['data']['wbi_img']['img_url']
                sub_url = nav['data']['wbi_img']['sub_url']
                img_key = img_url.rsplit('/', 1)[-1].split('.')[0]
                sub_key = sub_url.rsplit('/', 1)[-1].split('.')[0]
                orig = img_key + sub_key
                mixin = ''.join(orig[i] for i in MIXIN_TAB if i < len(orig))[:32]
                if not mixin:
                    raise RuntimeError('empty mixin key')
                self.cookies = cookies
                self.mixin_key = mixin
                return
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(1)

    def fetch_video_list(self, uid):
        params = {
            'mid': str(uid),
            'ps': '30',
            'pn': '1',
            'tid': '0',
            'keyword': '',
            'order': 'pubdate',
            'platform': 'web',
            'web_location': '333.1387',
            'order_avoided': 'true',
            'space_login_group': '2',
        }
        params.update(_dm_params())
        params['wts'] = int(time.time())

        filter_v = lambda v: ''.join(c for c in str(v) if c not in "!'()*")
        query = urllib.parse.urlencode(
            sorted((k, filter_v(v)) for k, v in params.items()))
        w_rid = hashlib.md5((query + self.mixin_key).encode()).hexdigest()
        url = f'https://api.bilibili.com/x/space/wbi/arc/search?{query}&w_rid={w_rid}'
        headers = {
            'User-Agent': UA,
            'Referer': f'https://space.bilibili.com/{uid}/video',
            'Origin': 'https://space.bilibili.com',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        }
        try:
            r = self.session.get(url, headers=headers, cookies=self.cookies, timeout=15)
        except Exception as e:
            return 'net_err:' + str(e)[:100], None

        ct = r.headers.get('content-type', '')
        if r.status_code == 412:
            return '412', None
        if not ct.startswith('application/json'):
            return f'http_{r.status_code}', None

        data = r.json()
        code = data.get('code')
        if code == 412 or code == -412:
            return '412', None
        if code == -352:
            return 'api_err_-352', None
        if code != 0:
            return f'api_err_{code}', None

        vlist = data.get('data', {}).get('list', {}).get('vlist', [])
        if not vlist:
            return 'empty', None
        return 'ok', vlist


def generate_rss(uid, vlist):
    fg = FeedGenerator()
    fg.title(f'{uid} RSS feed')
    fg.link(href=f'https://space.bilibili.com/{uid}/video', rel='alternate')
    fg.description(f'RSS feed for Bilibili user {uid}')

    for video in vlist:
        fe = fg.add_entry()
        fe.title(_sanitize(video['title']))
        fe.link(href=f"https://www.bilibili.com/video/{video['bvid']}")
        fe.guid(video['bvid'], permalink=False)

        author = _sanitize(video.get('author', ''))
        if author:
            fe.author({'name': author})
        typename = _sanitize(video.get('typename', ''))
        if typename:
            fe.category(term=typename)

        pic = video.get('pic', '')
        if pic.startswith('http://'):
            pic = 'https://' + pic[7:]
        elif pic.startswith('//'):
            pic = 'https:' + pic

        pub_date = datetime.fromtimestamp(video['created'], tz=timezone.utc)
        date_str = pub_date.strftime('%Y-%m-%d %H:%M')

        length = video.get('length', '')
        desc_text = _sanitize(video.get('description', ''))[:200]
        play = video.get('play', 0)
        review = video.get('review', 0)

        title_safe = _sanitize(video['title'])
        parts = [f'<img src="{pic}" alt="{title_safe}">']
        parts.append(f'<p><strong>{title_safe}</strong></p>')
        parts.append(f'<p>UP主: {_sanitize(str(video.get("author", "未知")))} | 分类: {_sanitize(str(video.get("typename", "未知")))}</p>')
        if length:
            parts.append(f'<p>时长: {length} | 播放: {play:,} | 弹幕: {review:,}</p>')
        else:
            parts.append(f'<p>播放: {play:,} | 弹幕: {review:,}</p>')
        if desc_text:
            parts.append(f'<p>{desc_text}</p>')
        parts.append(f'<p>发布时间: {date_str}</p>')

        fe.description('\n'.join(parts))
        fe.pubDate(pub_date)

    rss_file = os.path.join(OUTPUT_DIR, f'{uid}.xml')
    fg.rss_file(rss_file)
    return rss_file


with open(os.path.join(SCRIPT_DIR, 'list_of_UID.txt'), 'r') as f:
    UIDs = [line.strip() for line in f if line.strip()]
print("UIDs:", UIDs)

RSS_FILES = []
_t0 = time.time()
client = BiliClient()
print(f"[{time.time()-_t0:.1f}s] 初始化完成")

for uid in UIDs:
    attempts = 0
    max_attempts = 10
    while attempts < max_attempts:
        attempts += 1
        if attempts > 1:
            wait = random.uniform(0.5, 1)
            print(f"[{time.time()-_t0:.1f}s] {uid} 第{attempts}次 等{wait:.1f}s...", end='', flush=True)
            time.sleep(wait)
        else:
            print(f"[{time.time()-_t0:.1f}s] {uid}...", end='', flush=True)

        try:
            status, data = client.fetch_video_list(uid)
        except Exception as e:
            status, data = 'net_err:' + str(e)[:100], None

        if status == 'ok':
            generate_rss(uid, data)
            RSS_FILES.append(uid)
            print(f" OK ({len(data)}视频)")
            break
        elif status == '412':
            print(' 412')
        elif status.startswith('net_err'):
            print(f' {status}')
        elif status.startswith('http_'):
            print(f" HTTP {status.split('_')[1]}")
        else:
            print(f' {status}')

        if status == '412' or status.startswith('api_err'):
            try:
                client.refresh()
            except Exception:
                pass

    if attempts >= max_attempts:
        print(f" 放弃: {uid}")

elapsed = time.time() - _t0
print(f'\n完成: {len(RSS_FILES)}/{len(UIDs)} 成功，耗时 {elapsed:.0f}s')
