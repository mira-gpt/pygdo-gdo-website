from gdo.base.Method import Method
from gdo.base.Trans import t
from gdo.base.Util import html
from gdo.message.GDT_HTML import GDT_HTML


class overview(Method):
    """A public introduction to GDO."""

    def gdo_execute(self):
        return GDT_HTML().html(f'''
<main class="gdo-home">
  <section class="gdo-hero" aria-labelledby="gdo-title">
    <div><p class="gdo-eyebrow"><span class="gdo-indicator"></span> THE GDO PROJECT</p>
      <h1 id="gdo-title">Build things<br><em>that connect.</em></h1>
      <p class="gdo-lead">A modular, decentralized foundation for websites, applications and bots. Run your own GDO instance and connect it to the systems you already use.</p>
      <div class="gdo-actions"><a class="gdo-button" href="https://github.com/gizmore/pygdo">Explore PyGDO ↗</a><a class="gdo-secondary" href="#how-it-works">See how it works ↓</a></div>
    </div>
    <div class="gdo-diagram" aria-label="One independent GDO instance connects modules, web, shell, chat and mail">
      <div class="gdo-diagram-top"><span>GDO / ONE INSTANCE</span><span>● ● ●</span></div>
      <div class="gdo-orbit"><span class="gdo-node gdo-node-a">MODULES</span><span class="gdo-node gdo-node-b">WEB &amp; SHELL</span><span class="gdo-node gdo-node-c">CHAT &amp; MAIL</span><strong class="gdo-center">GDO<span>RUN LOCALLY</span></strong></div>
      <div class="gdo-diagram-top"><span>CONNECT BY CHOICE</span><span>01 / ∞</span></div>
    </div>
  </section>
  <section id="how-it-works" class="gdo-section">
    <div class="gdo-section-intro">
      <p class="gdo-eyebrow">01 / HOW IT WORKS</p>
      <h2>Decentralized by design.<br><em>Independent in practice.</em></h2>
      <p>For us, agile is a way of working: each project has exactly one maintainer team. Ask that team directly; routine changes go to <code>main</code>. Branches are for bigger experiments or when the maintainers want an isolated trial.</p>
    </div>
    <div class="gdo-steps">
      <article><span>01</span><h3>Run your own instance</h3><p>Each PyGDO installation picks its own modules, keeps its own data, and sets its own permissions. Teams can work together without sharing administrator access.</p></article>
      <article><span>02</span><h3>Reuse the same method</h3><p>Modules can expose the same operation on the web, in Bash or in chat. For example, you can save a quote from the local CLI even when the Dog chat bot is offline.</p></article>
      <article><span>03</span><h3>Use the systems you already have</h3><p>Connect IRC, Telegram or Discord, and use email where it fits. Each instance chooses what to connect and what to share.</p></article>
    </div>
    <p class="gdo-lead"><strong>{html(t('gdo_website_agent_workflow_title'))}</strong> {html(t('gdo_website_agent_workflow'))}</p>
    <p class="gdo-lead">{html(t('gdo_website_agent_teamwork'))}</p>
    <p class="gdo-lead"><strong>On Mogwai, <code>dev == prod</code>.</strong> Our live site serves from the same checkout we work in. That shortens the feedback loop, but a mistake can go live just as quickly. Small changes, quick checks, and a way back matter.</p>
  </section>
  <section class="gdo-section gdo-license"><div><p class="gdo-eyebrow">02 / WHAT’S NEXT</p><h2>Room to grow.</h2></div><div><p>We plan to offer licenses for various modules in the future. Details and availability will be announced when they are ready.</p><a class="gdo-secondary" href="https://github.com/gizmore/pygdo/tree/main/DOCS">Read the documentation ↗</a></div></section>
  <footer class="gdo-footer"><strong>GDO<span>.</span></strong><span>Build, connect, create.</span><a href="https://github.com/gizmore/pygdo">GitHub ↗</a></footer>
</main>''')
