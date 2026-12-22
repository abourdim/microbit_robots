// Text and links of the web pages. A page with <body data-board="4wd_1s"> shows the 4WD 1S robot; without it, the list of six.
const folder = b => b.replace('_', '_microbit_robot_');   // 4wd_1s -> 4wd_microbit_robot_1s
const REPO = 'https://github.com/abourdim/microbit_robots';
const GUIDE = {'4wd_1s': 'docs/assembly/atelier.html'};   // robots that have their own mission book, path inside the robot's folder
const NAMES = {'4wd_1s': '4WD 1S', '4wd_2s': '4WD 2S', '4wd_4aa': '4WD 4×AA', '2wd_1s': '2WD 1S', '2wd_2s': '2WD 2S', '2wd_4aa': '2WD 4×AA'};
const TEXT = {
  fr: {
    name: 'Français', title: 'Robots micro:bit', all: 'Voir les six robots',
    intro: 'Six cartes de robot pour micro:bit V2. Choisis la tienne : son nom est donné par le nombre de roues motrices et par la batterie.',
    wheels: {'4wd': '4 roues motrices', '2wd': '2 roues motrices et une bille à l’avant'},
    power: {'1s': 'une batterie 18650, rechargée par USB-C', '2s': 'deux batteries 18650', '4aa': 'quatre piles AA'},
    care: {
      '1s': 'Utilise une seule batterie à la fois : dans le support, sur J1 ou sur J3.',
      '2s': 'Recharge les batteries hors du robot, avec un chargeur adapté.',
      '4aa': 'Quatre piles alcalines ou NiMH. La carte ne les recharge pas : sors-les du robot pour les recharger.'},
    guide: 'Ouvrir le livre des 12 missions', files: 'Voir les fichiers de cette carte (KiCad)',
    drawing: 'Dessin fait par ordinateur. Certains petits composants ne sont pas dessinés.',
    state: 'Carte vérifiée sur ordinateur, pas encore testée en vrai.'},
  en: {
    name: 'English', title: 'micro:bit robots', all: 'See all six robots',
    intro: 'Six robot boards for the micro:bit V2. Pick yours: the name gives the number of driven wheels and the battery.',
    wheels: {'4wd': '4 driven wheels', '2wd': '2 driven wheels and a ball caster at the front'},
    power: {'1s': 'one 18650 battery, charged over USB-C', '2s': 'two 18650 batteries', '4aa': 'four AA batteries'},
    care: {
      '1s': 'Use only one battery at a time: in the holder, on J1 or on J3.',
      '2s': 'Charge the batteries outside the robot, with a suitable charger.',
      '4aa': 'Four alkaline or NiMH batteries. The board does not charge them: take them out of the robot to recharge them.'},
    guide: 'Open the book of 12 missions', files: 'See the files of this board (KiCad)',
    drawing: 'Computer drawing. Some small parts are not drawn.',
    state: 'Checked on a computer, not yet tested for real.'},
  ar: {
    name: 'العربية', title: 'روبوتات micro:bit', all: 'عرض الروبوتات الستة',
    intro: 'ست لوحات روبوت لـ micro:bit V2. اختر لوحتك: الاسم يدل على عدد العجلات المحرِّكة وعلى نوع البطارية.',
    wheels: {'4wd': '4 عجلات محرِّكة', '2wd': 'عجلتان محرِّكتان وكرة ارتكاز في الأمام'},
    power: {'1s': 'بطارية 18650 واحدة تُشحن عبر USB-C', '2s': 'بطاريتا 18650', '4aa': 'أربع بطاريات AA'},
    care: {
      '1s': 'استعمل بطارية واحدة فقط في كل مرة: في الحامل أو على J1 أو على J3.',
      '2s': 'اشحن البطاريتين خارج الروبوت بشاحن مناسب.',
      '4aa': 'أربع بطاريات قلوية أو NiMH. اللوحة لا تشحنها: أخرجها من الروبوت لشحنها.'},
    guide: 'افتح كتاب المهمات الاثنتي عشرة', files: 'ملفات هذه اللوحة (KiCad)',
    drawing: 'رسم بالحاسوب. بعض القطع الصغيرة غير مرسومة.',
    state: 'لوحة تم التحقق منها على الحاسوب، ولم تُجرَّب بعد في الواقع.'}};

const board = document.body.dataset.board, root = board ? '../' : '';
const asked = new URLSearchParams(location.search).get('lang');
const pick = l => TEXT[l] ? l : null;
let lang = pick(asked) || pick((navigator.language || '').slice(0, 2)) || 'fr';

const summary = (b, t) => { const [w, p] = b.split('_'); return `${t.wheels[w]}, ${t.power[p]}` };
const picture = b => `<img src="${root}site/img/${b}.jpg" width="1000" height="1081" alt="${NAMES[b]}">`;
const comma = s => lang === 'ar' ? s.replace(', ', '، ') : s;

function robot(t) {
  const guide = GUIDE[board] ? `<a class="main" href="${GUIDE[board]}?lang=${lang}">${t.guide}</a>` : '';
  return `<div class="robot"><div>${picture(board)}<p class="note">${t.drawing}</p></div><div>
    <h1 dir="ltr">${NAMES[board]}</h1><p>${comma(summary(board, t))}</p><p class="power">${t.care[board.split('_')[1]]}</p>
    <div class="go">${guide}<a href="${REPO}/tree/main/${folder(board)}">${t.files}</a><a href="../?lang=${lang}">${t.all}</a></div>
    <p class="note">${t.state}</p></div></div>`;
}
const list = t => `<h1>${t.title}</h1><p>${t.intro}</p><ul class="list">${Object.keys(NAMES).map(b =>
  `<li><a href="${folder(b)}/?lang=${lang}">${picture(b)}<h2 dir="ltr">${NAMES[b]}</h2><span>${comma(summary(b, t))}</span></a></li>`).join('')}</ul>`;

function draw() {
  const t = TEXT[lang], h = document.documentElement;
  h.lang = lang; h.dir = lang === 'ar' ? 'rtl' : 'ltr';
  document.title = board ? `${NAMES[board]} · ${t.title}` : t.title;
  document.querySelector('main').innerHTML = `<header><a href="https://workshop-diy.org"><img src="${root}site/logo_wdiy.svg" alt="workshop-diy.org"></a>
    <div class="seg">${Object.keys(TEXT).map(l => `<button lang="${l}" aria-pressed="${l === lang}">${TEXT[l].name}</button>`).join('')}</div></header>${board ? robot(t) : list(t)}`;
  document.querySelectorAll('.seg button').forEach(b => b.onclick = () => { lang = b.lang; draw() });
}
draw();
