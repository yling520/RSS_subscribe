<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<!-- ↓↓↓ 改这里：标题 ↓↓↓ -->
<title>RSS 订阅 · 把全世界的更新收进你的订阅流</title>
<meta name="description" content="轻量、自托管的 RSS 订阅服务，自动抓取、全文输出、关键词过滤、多端同步。" />
<meta name="theme-color" content="#05060a" />
<style>
  html{background:#05060a;scroll-behavior:smooth}
  *{box-sizing:border-box;margin:0;padding:0}
  body{
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;
    color:#e6edf7;line-height:1.6;background:transparent;
    -webkit-font-smoothing:antialiased;overflow-x:hidden;
  }
  a{color:inherit}

  /* ---------- 背景层 ---------- */
  .bg{
    position:fixed;inset:0;z-index:-3;pointer-events:none;
    background:
      radial-gradient(60% 50% at 50% 0%, rgba(56,189,248,.18), transparent 70%),
      radial-gradient(40% 40% at 88% 18%, rgba(168,85,247,.15), transparent 70%),
      radial-gradient(48% 48% at 8% 62%, rgba(251,146,60,.10), transparent 70%),
      #05060a;
  }
  .grid{
    position:fixed;inset:0;z-index:-2;pointer-events:none;
    background-image:
      linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
    background-size:56px 56px;
    -webkit-mask-image:radial-gradient(ellipse 80% 60% at 50% 0%, #000 25%, transparent 78%);
    mask-image:radial-gradient(ellipse 80% 60% at 50% 0%, #000 25%, transparent 78%);
  }
  .glow{
    position:fixed;inset:0;z-index:-1;pointer-events:none;
    background:radial-gradient(620px circle at var(--gx,50%) var(--gy,0%), rgba(56,189,248,.08), transparent 62%);
  }

  /* ---------- 导航 ---------- */
  .nav{
    position:sticky;top:0;z-index:50;
    backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
    background:rgba(5,6,10,.72);
    border-bottom:1px solid rgba(255,255,255,.06);
  }
  .nav-inner{
    max-width:1100px;margin:0 auto;padding:0 24px;height:62px;
    display:flex;align-items:center;gap:24px;
  }
  .brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:.01em;text-decoration:none;color:#fff}
  .brand-dot{
    width:10px;height:10px;border-radius:50%;background:#fb923c;
    box-shadow:0 0 0 4px rgba(251,146,60,.14), 0 0 18px rgba(251,146,60,.85);
  }
  .nav-links{display:flex;gap:24px;margin-left:auto}
  .nav-links a{color:#8b96ab;text-decoration:none;font-size:14px;transition:color .2s}
  .nav-links a:hover{color:#fff}

  /* ---------- 按钮 ---------- */
  .btn{
    display:inline-flex;align-items:center;gap:8px;
    padding:11px 20px;border-radius:10px;font-size:14px;font-weight:700;
    text-decoration:none;cursor:pointer;font-family:inherit;
    border:1px solid transparent;white-space:nowrap;
    transition:transform .2s, box-shadow .2s, background .2s, border-color .2s;
  }
  .btn-primary{
    color:#04070d;
    background:linear-gradient(135deg,#38bdf8,#a855f7);
    box-shadow:0 8px 30px -10px rgba(56,189,248,.75);
  }
  .btn-primary:hover{transform:translateY(-2px);box-shadow:0 16px 42px -10px rgba(168,85,247,.85)}
  .btn-ghost{
    color:#cbd5e1;border-color:rgba(255,255,255,.12);
    background:rgba(255,255,255,.03);
  }
  .btn-ghost:hover{transform:translateY(-2px);border-color:rgba(255,255,255,.3);background:rgba(255,255,255,.07)}

  /* ---------- Hero ---------- */
  .hero{
    max-width:1100px;margin:0 auto;padding:84px 24px 40px;
    display:grid;grid-template-columns:1.08fr .92fr;gap:56px;align-items:center;
  }
  .badge{
    display:inline-flex;align-items:center;gap:8px;
    font-size:12px;letter-spacing:.05em;color:#a5b4c8;
    padding:6px 14px;border-radius:999px;
    border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.04);
  }
  .pulse{
    width:6px;height:6px;border-radius:50%;background:#22c55e;
    animation:pulse 2s infinite;
  }
  @keyframes pulse{
    0%{box-shadow:0 0 0 0 rgba(34,197,94,.55)}
    70%{box-shadow:0 0 0 8px rgba(34,197,94,0)}
    100%{box-shadow:0 0 0 0 rgba(34,197,94,0)}
  }
  h1{
    font-size:clamp(34px,5vw,56px);line-height:1.08;
    letter-spacing:-.025em;font-weight:800;margin:22px 0 18px;
  }
  .grad{
    background:linear-gradient(100deg,#38bdf8 0%,#a855f7 48%,#fb923c 100%);
    -webkit-background-clip:text;background-clip:text;color:transparent;
  }
  .lead{color:#93a1b5;font-size:17px;max-width:52ch}
  .cta{display:flex;gap:14px;margin:32px 0 40px;flex-wrap:wrap}
  .stats{
    display:flex;gap:40px;flex-wrap:wrap;
    padding-top:28px;border-top:1px solid rgba(255,255,255,.07);
  }
  .stat{display:flex;flex-direction:column;gap:2px}
  .stat b{
    font-size:27px;font-weight:800;color:#fff;
    font-variant-numeric:tabular-nums;letter-spacing:-.02em;
  }
  .stat span{font-size:12px;color:#7d8899;letter-spacing:.06em}

  /* ---------- 终端 ---------- */
  .terminal{
    border-radius:14px;overflow:hidden;
    border:1px solid rgba(255,255,255,.1);
    background:linear-gradient(180deg,rgba(16,20,30,.96),rgba(9,12,20,.96));
    box-shadow:0 34px 90px -34px rgba(0,0,0,.95);
  }
  .term-bar{
    display:flex;align-items:center;gap:7px;padding:11px 14px;
    background:rgba(255,255,255,.04);
    border-bottom:1px solid rgba(255,255,255,.07);
  }
  .term-bar i{width:11px;height:11px;border-radius:50%;display:block}
  .term-bar i:nth-child(1){background:#ff5f57}
  .term-bar i:nth-child(2){background:#febc2e}
  .term-bar i:nth-child(3){background:#28c840}
  .term-title{
    margin-left:8px;font-size:12px;color:#6b7688;
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
  }
  .term-body{
    padding:18px;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
    font-size:13px;line-height:1.95;color:#c7d2e0;overflow-x:auto;
  }
  .term-body .c{color:#4b5769}
  .term-body .g{color:#4ade80}
  .term-body .b{color:#38bdf8}
  .term-body .o{color:#fb923c}
  .cursor{
    display:inline-block;width:7px;height:14px;background:#38bdf8;
    vertical-align:-2px;animation:blink 1.1s steps(1) infinite;
  }
  @keyframes blink{50%{opacity:0}}

  /* ---------- 通用区块 ---------- */
  .sec{margin-top:104px;padding:0 24px}
  .wrap{max-width:1100px;margin:0 auto}
  .sec-head{text-align:center;margin-bottom:48px}
  .sec-head h2{font-size:clamp(26px,3.6vw,36px);letter-spacing:-.02em;font-weight:800}
  .sec-head p{color:#8b96ab;margin-top:12px;font-size:15px}

  /* ---------- 特性卡片 ---------- */
  .features{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
  .card{
    position:relative;padding:26px;border-radius:16px;overflow:hidden;
    border:1px solid rgba(255,255,255,.08);
    background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.015));
    transition:transform .25s, border-color .25s, box-shadow .25s;
  }
  .card::before{
    content:"";position:absolute;inset:0;opacity:0;transition:opacity .3s;pointer-events:none;
    background:radial-gradient(400px circle at var(--mx,50%) var(--my,0%), rgba(56,189,248,.13), transparent 60%);
  }
  .card:hover{transform:translateY(-4px);border-color:rgba(56,189,248,.35);box-shadow:0 22px 54px -28px rgba(56,189,248,.6)}
  .card:hover::before{opacity:1}
  .card .ico{
    width:42px;height:42px;border-radius:12px;display:grid;place-items:center;
    font-size:20px;margin-bottom:16px;
    background:linear-gradient(135deg,rgba(56,189,248,.18),rgba(168,85,247,.18));
    border:1px solid rgba(255,255,255,.08);
  }
  .card h3{font-size:16px;margin-bottom:8px;font-weight:700}
  .card p{font-size:14px;color:#8b96ab;line-height:1.72}

  /* ---------- 订阅源 ---------- */
  .feeds{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
  .feed{
    display:flex;align-items:center;gap:14px;padding:18px 20px;border-radius:14px;
    border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.03);
    transition:border-color .25s, background .25s;
  }
  .feed:hover{border-color:rgba(251,146,60,.4);background:rgba(251,146,60,.05)}
  .feed-ico{
    width:38px;height:38px;flex:0 0 38px;border-radius:10px;display:grid;place-items:center;
    font-size:16px;font-weight:800;color:#fb923c;
    background:rgba(251,146,60,.14);border:1px solid rgba(251,146,60,.25);
  }
  .feed-info{min-width:0;flex:1}
  .feed-info b{display:block;font-size:14px;font-weight:700;margin-bottom:2px}
  .feed-info code{
    display:block;font-size:12px;color:#7d8899;
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
    white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  }
  .copy{
    flex:0 0 auto;padding:7px 12px;font-size:12px;border-radius:8px;cursor:pointer;
    border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.04);
    color:#cbd5e1;font-family:inherit;transition:.2s;
  }
  .copy:hover{border-color:rgba(251,146,60,.55);color:#fb923c}
  .copy.done{border-color:rgba(34,197,94,.55);color:#4ade80}

  /* ---------- 快速开始 ---------- */
  .steps{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-bottom:28px}
  .step{padding:22px;border-radius:14px;border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.03)}
  .step .n{
    width:26px;height:26px;border-radius:8px;display:grid;place-items:center;
    font-size:13px;font-weight:800;color:#04070d;margin-bottom:14px;
    background:linear-gradient(135deg,#38bdf8,#a855f7);
  }
  .step h4{font-size:15px;margin-bottom:6px;font-weight:700}
  .step p{font-size:13.5px;color:#8b96ab;line-height:1.7}
  pre{
    border-radius:14px;border:1px solid rgba(255,255,255,.08);
    background:linear-gradient(180deg,rgba(16,20,30,.92),rgba(9,12,20,.92));
    padding:22px;overflow-x:auto;
    font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
    font-size:13.5px;line-height:1.95;color:#c7d2e0;
  }
  pre .c{color:#4b5769}
  pre .g{color:#4ade80}
  pre .b{color:#38bdf8}
  pre .o{color:#fb923c}

  /* ---------- 页脚 ---------- */
  footer{
    margin-top:110px;padding:34px 24px;
    border-top:1px solid rgba(255,255,255,.07);
    color:#6b7688;font-size:13px;
  }
  .foot-inner{
    max-width:1100px;margin:0 auto;
    display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;align-items:center;
  }
  .foot-inner b{color:#a5b4c8;font-weight:600}
  .foot-tag{
    padding:5px 12px;border-radius:999px;font-size:12px;
    border:1px solid rgba(251,146,60,.28);background:rgba(251,146,60,.08);color:#fb923c;
  }

  /* ---------- 进场动画 ---------- */
  .reveal{
    opacity:0;transform:translateY(24px);
    transition:opacity .7s cubic-bezier(.22,1,.36,1), transform .7s cubic-bezier(.22,1,.36,1);
  }
  .reveal.in{opacity:1;transform:none}

  /* ---------- 响应式 ---------- */
  @media (max-width:900px){
    .hero{grid-template-columns:1fr;gap:44px;padding-top:56px}
    .features{grid-template-columns:repeat(2,1fr)}
    .feeds{grid-template-columns:1fr}
    .steps{grid-template-columns:1fr}
    .nav-links{display:none}
    .nav-cta{margin-left:auto}
  }
  @media (max-width:560px){
    .features{grid-template-columns:1fr}
    .stats{gap:26px}
    .stat b{font-size:23px}
  }
</style>
</head>
<body>

<div class="bg"></div>
<div class="grid"></div>
<div class="glow"></div>

<!-- ================= 导航 ================= -->
<header class="nav">
  <div class="nav-inner">
    <!-- ↓ 改这里：项目名 -->
    <a class="brand" href="#"><span class="brand-dot"></span>RSS 订阅</a>
    <nav class="nav-links">
      <a href="#features">特性</a>
      <a href="#feeds">订阅源</a>
      <a href="#start">快速开始</a>
    </nav>
    <!-- ↓ 改这里：仓库地址 -->
    <a class="btn btn-ghost nav-cta" href="https://github.com/你的用户名/你的仓库" target="_blank" rel="noopener">GitHub ↗</a>
  </div>
</header>

<!-- ================= Hero ================= -->
<section class="hero">
  <div class="hero-left">
    <span class="badge"><i class="pulse"></i> v2026-12-15 · 已部署上线</span>
    <h1>把全世界的更新<br><span class="grad">收进你的订阅流</span></h1>
    <p class="lead">
      一个轻量、自托管的 RSS 订阅服务。自动抓取、全文输出、关键词过滤、多端同步——
      告别算法推荐，只留下你真正想读的内容。
    </p>
    <div class="cta">
      <a class="btn btn-primary" href="#feeds">开始订阅 →</a>
      <!-- ↓ 改这里：仓库地址 -->
      <a class="btn btn-ghost" href="https://github.com/你的用户名/你的仓库" target="_blank" rel="noopener">查看源码 ↗</a>
    </div>
    <div class="stats">
      <div class="stat"><b data-count="128">0</b><span>订阅源</span></div>
      <div class="stat"><b data-count="99.9" data-suffix="%">0</b><span>在线率</span></div>
      <div class="stat"><b data-count="12" data-suffix=" min">0</b><span>平均更新</span></div>
    </div>
  </div>

  <div class="hero-right">
    <div class="terminal">
      <div class="term-bar">
        <i></i><i></i><i></i>
        <span class="term-title">~/rss — zsh</span>
      </div>
      <div class="term-body">
<span class="c">$</span> git clone https://github.com/你的用户名/你的仓库.git<br />
<span class="c">$</span> cd 你的仓库 &amp;&amp; npm install<br />
<span class="c">$</span> npm run dev<br /><br />
<span class="g">▲ RSS 订阅服务已启动</span><br />
&nbsp;&nbsp;<span class="b">➜</span> 本地:&nbsp;&nbsp;http://localhost:3000<br />
&nbsp;&nbsp;<span class="b">➜</span> 订阅:&nbsp;&nbsp;/feed.xml<br />
&nbsp;&nbsp;<span class="o">➜</span> 状态:&nbsp;&nbsp;已抓取 128 个源<span class="cursor"></span>
      </div>
    </div>
  </div>
</section>

<!-- ================= 特性 ================= -->
<section class="sec" id="features">
  <div class="wrap">
    <div class="sec-head reveal">
      <h2>为什么选择它</h2>
      <p>该有的都有，不该有的一个没有</p>
    </div>
    <div class="features">
      <div class="card reveal">
        <div class="ico">⚡</div>
        <h3>自动抓取</h3>
        <p>定时轮询所有订阅源，支持自定义间隔，新文章自动入库并推送提醒，无需手动刷新。</p>
      </div>
      <div class="card reveal">
        <div class="ico">📰</div>
        <h3>全文输出</h3>
        <p>自动补全摘要源缺失的正文内容，干净排版、去除广告，阅读体验直接拉满。</p>
      </div>
      <div class="card reveal">
        <div class="ico">🔍</div>
        <h3>关键词过滤</h3>
        <p>支持包含 / 排除规则与正则表达式，只把命中主题的内容送进你的订阅流。</p>
      </div>
      <div class="card reveal">
        <div class="ico">☁️</div>
        <h3>多端同步</h3>
        <p>一份标准 RSS / Atom / JSON Feed 输出，阅读器、App、Bot 随便接。</p>
      </div>
      <div class="card reveal">
        <div class="ico">🚀</div>
        <h3>极速部署</h3>
        <p>原生 GitHub Pages 友好，一条命令即可上线，零服务器成本。</p>
      </div>
      <div class="card reveal">
        <div class="ico">🧩</div>
        <h3>开源可扩展</h3>
        <p>MIT 协议，代码结构清晰，自定义解析器、通知渠道随你扩展。</p>
      </div>
    </div>
  </div>
</section>

<!-- ================= 订阅源 ================= -->
<section class="sec" id="feeds">
  <div class="wrap">
    <div class="sec-head reveal">
      <h2>内置订阅源</h2>
      <p>点击右侧按钮即可复制订阅地址</p>
    </div>
    <div class="feeds">
      <div class="feed reveal">
        <div class="feed-ico">掘</div>
        <div class="feed-info">
          <b>掘金 · 前端</b>
          <code>https://example.com/feeds/juejin-frontend.xml</code>
        </div>
        <button class="copy" data-copy="https://example.com/feeds/juejin-frontend.xml">复制</button>
      </div>
      <div class="feed reveal">
        <div class="feed-ico">少</div>
        <div class="feed-info">
          <b>少数派</b>
          <code>https://example.com/feeds/sspai.xml</code>
        </div>
        <button class="copy" data-copy="https://example.com/feeds/sspai.xml">复制</button>
      </div>
      <div class="feed reveal">
        <div class="feed-ico">HN</div>
        <div class="feed-info">
          <b>Hacker News · Top</b>
          <code>https://example.com/feeds/hn-top.xml</code>
        </div>
        <button class="copy" data-copy="https://example.com/feeds/hn-top.xml">复制</button>
      </div>
      <div class="feed reveal">
        <div class="feed-ico">阮</div>
        <div class="feed-info">
          <b>阮一峰的网络日志</b>
          <code>https://example.com/feeds/ruanyf.xml</code>
        </div>
        <button class="copy" data-copy="https://example.com/feeds/ruanyf.xml">复制</button>
      </div>
    </div>
  </div>
</section>

<!-- ================= 快速开始 ================= -->
<section class="sec" id="start">
  <div class="wrap">
    <div class="sec-head reveal">
      <h2>三步跑起来</h2>
      <p>不到两分钟，你就能拥有自己的订阅服务</p>
    </div>
    <div class="steps">
      <div class="step reveal">
        <div class="n">1</div>
        <h4>克隆仓库</h4>
        <p>把项目拉到本地，或者直接 Fork 一份到自己的账号下。</p>
      </div>
      <div class="step reveal">
        <div class="n">2</div>
        <h4>配置订阅源</h4>
        <p>在 config 里填入想要的 RSS 地址，支持分组与过滤规则。</p>
      </div>
      <div class="step reveal">
        <div class="n">3</div>
        <h4>部署上线</h4>
        <p>推送到 main 分支，GitHub Pages 自动构建，域名即刻生效。</p>
      </div>
    </div>
<pre><span class="c"># 1. 获取代码</span>
git clone https://github.com/你的用户名/你的仓库.git
cd 你的仓库

<span class="c"># 2. 配置订阅源（config.yaml）</span>
<span class="b">sources:</span>
  - <span class="o">https://example.com/feed.xml</span>
  - <span class="o">https://example.com/atom.xml</span>
<span class="b">interval:</span> <span class="g">15m</span>
<span class="b">filter:</span>
  <span class="b">include:</span> [<span class="o">"AI"</span>, <span class="o">"前端"</span>]
  <span class="b">exclude:</span> [<span class="o">"广告"</span>]

<span class="c"># 3. 构建并部署</span>
npm install
npm run build
git push origin main   <span class="c"># GitHub Pages 自动上线 🎉</span></pre>
  </div>
</section>

<!-- ================= 页脚 ================= -->
<footer>
  <div class="foot-inner">
    <div>© 2026 <b>RSS 订阅</b> · MIT License</div>
    <div class="foot-tag">版本 2026-12-15</div>
    <div>制作人：<b>土间埋</b></div>
  </div>
</footer>

<script>
  /* ---------- 鼠标跟随光晕 ---------- */
  const glow = document.querySelector('.glow');
  window.addEventListener('pointermove', (e) => {
    glow.style.setProperty('--gx', e.clientX + 'px');
    glow.style.setProperty('--gy', e.clientY + 'px');
  }, { passive: true });

  /* ---------- 卡片光晕跟随 ---------- */
  document.querySelectorAll('.card').forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  /* ---------- 进场动画 + 数字滚动 ---------- */
  function countUp(el) {
    const target = parseFloat(el.dataset.count);
    const suffix = el.dataset.suffix || '';
    const isFloat = !Number.isInteger(target);
    const dur = 1200;
    const start = performance.now();
    function tick(now) {
      const p = Math.min((now - start) / dur, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = target * eased;
      el.textContent = (isFloat ? val.toFixed(1) : Math.round(val)) + suffix;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add('in');
      if (en.target.dataset.count) countUp(en.target);
      io.unobserve(en.target);
    });
  }, { threshold: 0.15 });

  document.querySelectorAll('.reveal').forEach((el, i) => {
    el.style.transitionDelay = (i % 6) * 60 + 'ms';
    io.observe(el);
  });

  /* ---------- 复制订阅地址 ---------- */
  document.querySelectorAll('.copy').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const text = btn.dataset.copy;
      try {
        await navigator.clipboard.writeText(text);
      } catch (err) {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
      }
      const old = btn.textContent;
      btn.textContent = '已复制 ✓';
      btn.classList.add('done');
      setTimeout(() => {
        btn.textContent = old;
        btn.classList.remove('done');
      }, 1600);
    });
  });
</script>
</body>
</html>
