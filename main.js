document.documentElement.classList.add('js');
const reveals=document.querySelectorAll('.reveal');
if('IntersectionObserver' in window){const io=new IntersectionObserver(entries=>{for(const e of entries)if(e.isIntersecting){e.target.classList.add('visible');io.unobserve(e.target)}},{threshold:.075});reveals.forEach(x=>io.observe(x))}else reveals.forEach(x=>x.classList.add('visible'));
const projects=[...document.querySelectorAll('.project')].map(p=>({title:p.querySelector('h3').textContent,kind:p.dataset.showKind || p.querySelector('p').textContent,image:p.querySelector('img').getAttribute('src'),alt:p.querySelector('img').alt,href:p.querySelector('a').href}));
let current=0;
const show=document.getElementById('show-image'),label=document.getElementById('show-title'),kind=document.getElementById('show-kind'),link=document.getElementById('show-link'),count=document.getElementById('count');
function stepProject(delta){current=(current+delta+projects.length)%projects.length;const p=projects[current];show.src=p.image;show.alt=p.alt;label.textContent=p.title;kind.textContent=p.kind;link.href=p.href;count.textContent=String(current+1).padStart(2,'0')+' / '+String(projects.length).padStart(2,'0');show.classList.remove('switching');void show.offsetWidth;show.classList.add('switching')}
document.getElementById('prev').addEventListener('click',()=>stepProject(-1));document.getElementById('next').addEventListener('click',()=>stepProject(1));

// Accessible horizontal project gallery, synchronized with an always-visible scrollbar.
(() => {
  const gallery = document.getElementById('project-gallery');
  const range = document.getElementById('gallery-scroll');
  const prev = document.getElementById('gallery-prev');
  const next = document.getElementById('gallery-next');
  const position = document.getElementById('gallery-position');
  if (!gallery || !range || !prev || !next || !position) return;
  const cards = [...gallery.querySelectorAll('.detailed-project')];
  if (!cards.length) return;
  const scrollbar = range.closest('.gallery-scrollbar');
  let scrubbing = false;
  let lastPosition = '';
  const maxScroll = () => Math.max(0, gallery.scrollWidth - gallery.clientWidth);
  const cardStep = () => cards.length > 1 ? Math.max(1, cards[1].offsetLeft - cards[0].offsetLeft) : gallery.clientWidth;
  const scrollMode = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
  const update = () => {
    const max = maxScroll();
    const ratio = max ? gallery.scrollLeft / max : 0;
    if (!scrubbing) range.value = String(Math.round(Math.max(0, Math.min(1, ratio)) * 1000));
    const visible = cards.map((card, index) => {
      const bounds = card.getBoundingClientRect(), frame = gallery.getBoundingClientRect();
      const overlap = Math.max(0, Math.min(bounds.right, frame.right) - Math.max(bounds.left, frame.left));
      return {index, fraction: overlap / Math.max(1, bounds.width)};
    }).filter(item => item.fraction >= .5);
    const first = (visible[0]?.index ?? 0) + 1, last = (visible[visible.length-1]?.index ?? 0) + 1;
    const format = n => String(n).padStart(2,'0');
    const label = first === last ? format(first)+' / '+format(cards.length) : format(first)+'–'+format(last)+' / '+format(cards.length);
    if (label !== lastPosition) {
      position.textContent = label;
      range.setAttribute('aria-valuetext', first === last ? 'Project '+first+' of '+cards.length : 'Projects '+first+' to '+last+' of '+cards.length);
      lastPosition = label;
    }
    prev.disabled = gallery.scrollLeft <= 2;
    next.disabled = gallery.scrollLeft >= max - 2;
    range.disabled = max <= 2;
    range.style.setProperty('--thumb-width', Math.max(10, gallery.clientWidth / Math.max(1, gallery.scrollWidth) * 100) + '%');
  };
  const move = delta => {
    gallery.scrollTo({left: Math.max(0, Math.min(maxScroll(), gallery.scrollLeft + delta * cardStep())), behavior: scrollMode()});
  };
  const beginScrub = () => { scrubbing = true; gallery.classList.add('scrubbing'); };
  const endScrub = () => { scrubbing = false; gallery.classList.remove('scrubbing'); update(); };
  range.addEventListener('pointerdown', beginScrub);
  range.addEventListener('input', () => {
    if (!scrubbing) beginScrub();
    gallery.scrollLeft = Number(range.value) / 1000 * maxScroll();
    update();
  });
  range.addEventListener('change', endScrub);
  range.addEventListener('pointerup', endScrub);
  range.addEventListener('pointercancel', endScrub);
  range.addEventListener('blur', endScrub);
  range.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); endScrub(); move(e.key === 'ArrowLeft' ? -1 : 1); }
  });
  prev.addEventListener('click', () => move(-1));
  next.addEventListener('click', () => move(1));
  gallery.addEventListener('keydown', e => {
    if (e.target !== gallery) return;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); move(e.key === 'ArrowLeft' ? -1 : 1); }
  });
  gallery.addEventListener('scroll', update, {passive:true});
  window.addEventListener('resize', update, {passive:true});
  if ('ResizeObserver' in window) new ResizeObserver(update).observe(gallery);
  gallery.classList.add('enhanced');
  scrollbar.classList.add('enabled');
  update();
})();

// Light perspective tilt is progressive enhancement; touch users retain the
// default floating motion and system motion preferences remain respected.
(() => {
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  for (const art of document.querySelectorAll('.precision-art')) {
    const reset = () => {
      art.style.setProperty('--tilt-x', '0deg');
      art.style.setProperty('--tilt-y', '0deg');
    };
    art.addEventListener('pointermove', e => {
      if (!fine.matches || reduce.matches || e.pointerType === 'touch') return;
      const rect = art.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const x = (e.clientX - rect.left) / rect.width - .5;
      const y = (e.clientY - rect.top) / rect.height - .5;
      art.style.setProperty('--tilt-x', (-y * 7).toFixed(2) + 'deg');
      art.style.setProperty('--tilt-y', (x * 7).toFixed(2) + 'deg');
    }, {passive:true});
    art.addEventListener('pointerleave', reset, {passive:true});
    art.addEventListener('pointercancel', reset, {passive:true});
    if (reduce.addEventListener) reduce.addEventListener('change', reset);
  }
})();
if ('IntersectionObserver' in window) {
  const artObserver = new IntersectionObserver(entries => {
    for (const entry of entries) entry.target.classList.toggle('art-in-view', entry.isIntersecting);
  }, {rootMargin:'100px'});
  document.querySelectorAll('.precision-art').forEach(art => artObserver.observe(art));
  document.documentElement.classList.add('precision-observer');
}
