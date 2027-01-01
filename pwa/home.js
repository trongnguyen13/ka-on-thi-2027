const $ = id => document.getElementById(id);
const names = {};
const tutors = window.tutors;
const subjectKeys = {M:'ka-toan',V:'ka-van',A:'ka-anh',S:'ka-su',D:'ka-dia'};
for (const key of new Set([...Object.values(subjectKeys),...Object.keys(tutors)])) {
  $('course').add(new Option(tutors[key].name,key));
}
const books = {V:'v1', A:'anh', S:'su', D:'dia'};
for (const button of document.querySelectorAll('[data-subject]')) {
  const id = button.dataset.subject;
  names[id] = button.textContent.trim();
  button.onclick = () => {
    $('name').textContent = names[id];
    $('options').replaceChildren();
    function link(text, url) {
      const a = document.createElement('a');
      a.href = url;
      a.textContent = text;
      $('options').append(a);
    }
    if (books[id]) link(id === 'V' ? 'Ôn theo bài · Tập 1' : 'Ôn theo bài', 'Hoc-va-tu-kiem.html#' + books[id]);
    if (id === 'V') link('Ôn theo bài · Tập 2', 'Hoc-va-tu-kiem.html#v2');
    link(id === 'M' ? 'Thi thử theo chủ đề' : 'Thi thử THPT', 'Kiem-tra.html#T' + id);
    link('Luyện đề gốc', 'De-goc.html#' + id);
    const ai = document.createElement('button');
    ai.textContent = 'Học cùng ChatGPT';
    ai.onclick = () => {
      $('subject').close();
      $('course').value = subjectKeys[id];
      chooseTutor();
      show('tutor');
    };
    $('options').append(ai);
    show('subject');
  };
}
function chooseTutor() {
  const {topics} = tutors[$('course').value];
  $('topic').replaceChildren(new Option('Để gia sư gợi ý bài học',''));
  for (const [code,text] of Object.entries(topics)) {
    $('topic').add(new Option(text.split('\n')[0].split(' · tr.')[0].split(' · [tr.')[0],code));
  }
  $('topic').hidden = !Object.keys(topics).length;
  $('reading').open = false;
  promptText();
}
function promptText() {
  const key = $('course').value;
  const {name,description,topics} = tutors[key];
  const lesson = topics[$('topic').value];
  $('guide').href = key+'.txt';
  $('extract').textContent = (lesson || description).replaceAll('**','');
  $('reading').querySelector('summary').textContent = lesson ? 'Đọc bài trên máy' : 'Giới thiệu gia sư';
  const goal = lesson ? 'Hãy hỏi em từng câu theo bài dưới đây, chờ em trả lời rồi mới chữa.\n\n'+lesson :
    'Hãy hỏi em mục tiêu hôm nay trước khi bắt đầu.\n'+description;
  $('prompt').value = 'Em chọn KA · '+name+' lớp 12. Dùng hướng dẫn và tài liệu tại '+$('guide').href+
    ' (nếu không mở được, hãy nói rõ).\n'+goal;
  $('copied').textContent = '';
}
$('course').onchange = chooseTutor;
$('topic').onchange = promptText;
chooseTutor();
$('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText($('prompt').value);
    $('copied').textContent = 'Đã sao chép. Em có thể dán vào ChatGPT.';
  } catch {
    $('prompt').focus();
    $('prompt').select();
    $('copied').textContent = 'Chạm vào phần đã chọn rồi chọn Sao chép.';
  }
};
function show(id) {
  $(id).showModal();
  $(id).scrollTop = 0;
}
document.querySelectorAll('[data-open]').forEach(b => b.onclick = () => show(b.dataset.open));
for (const dialog of document.querySelectorAll('dialog')) {
  const close = document.createElement('button');
  close.setAttribute('aria-label','Đóng');
  close.innerHTML = '<svg><use href="#close"/></svg>';
  close.className = 'close';
  close.onclick = () => dialog.close();
  dialog.prepend(close);
  dialog.setAttribute('aria-label', dialog.querySelector('h2').textContent || 'Chọn cách học');
  dialog.onclose = () => {
    if (location.hash === '#' + dialog.id) history.replaceState(null,'',location.pathname);
  };
}
if (location.hash === '#offline') show('offline');

const packs = window.packs;
const ids = Object.keys(names);
const saved = new Set();
const entries = ids.flatMap(id => packs[id]);
const size = rows => (rows.reduce((n,row) => n+row[2],0)/1e6).toLocaleString('vi-VN',{maximumFractionDigits:1}) + ' MB';
const missing = id => packs[id].filter(([path,sha]) => !saved.has(KA.key(path,sha)));
const preference = id => 'ka-offline-' + id;
let running, available = false;
function render() {
  document.body.toggleAttribute('data-downloading',!!running);
  let count = 0;
  for (const id of ids) {
    const total = packs[id].length;
    const left = missing(id);
    const done = total - left.length;
    count += done;
    $('progress'+id).value = done;
    $('detail'+id).textContent = done + '/' + total + ' tệp · ' + (left.length ? size(left) : 'Đã tải đủ');
    $('get'+id).textContent = done ? 'Tải tiếp' : 'Tải';
    $('get'+id).hidden = !left.length;
    $('del'+id).hidden = !done;
    $('get'+id).disabled = $('del'+id).disabled = !!running;
  }
  $('summary').textContent = (running ? 'Đang tải · ' : '') + count + '/' + entries.length + ' tệp đề trên máy';
  $('pause').hidden = !running;
  $('all').disabled = !!running;
  $('all').hidden = count === entries.length;
  $('all').textContent = 'Tải ' + (count ? 'phần còn lại' : 'tất cả') + ' · ' + size(ids.flatMap(missing));
}
for (const id of ids) {
  const row = document.createElement('div');
  row.className = 'pack';
  row.innerHTML = '<span><b>' + names[id] + '</b><small id="detail'+id+'"></small><progress aria-label="'+names[id]+'" id="progress'+id+'" max="'+packs[id].length+'"></progress></span>' +
    '<button id="get'+id+'" disabled>Tải</button><button id="del'+id+'" disabled hidden>Xóa</button>';
  $('packs').append(row);
  $('get'+id).onclick = () => download([id]);
  $('del'+id).onclick = () => remove(id);
}
async function download(selection,updates=null) {
  if (running || !available) return;
  if (!navigator.onLine) {
    $('status').textContent = 'Hãy kết nối mạng để tải thêm đề.';
    return;
  }
  const ctrl = running = new AbortController();
  let failed = false;
  render();
  try {
    for (const id of selection) {
      if (ctrl.signal.aborted) break;
      $('status').textContent = 'Đang tải ' + names[id] + '…';
      const queue = updates ? updates[id] : missing(id);
      async function work() {
        while (queue.length && !ctrl.signal.aborted) {
          const [path,sha] = queue.shift();
          try {
            await KA.file(path,sha,ctrl.signal);
            saved.add(KA.key(path,sha));
            render();
          } catch (err) {
            if (!ctrl.signal.aborted) {
              failed = true;
              ctrl.abort();
            }
          }
        }
      }
      await Promise.all([work(),work(),work(),work()]);
      if (!updates && !missing(id).length) localStorage.setItem(preference(id),'yes');
    }
    $('status').textContent = failed ? 'Tải chưa xong. Kiểm tra mạng và dung lượng rồi tải tiếp.' :
      ctrl.signal.aborted ? 'Đã dừng. Các đề đã tải vẫn được giữ.' :
      updates ? 'Đã cập nhật đề trên máy.' : 'Đã tải đủ các môn đã chọn.';
  } catch {
    $('status').textContent = 'Kiểm tra dung lượng trống và quyền lưu dữ liệu của KA.';
  } finally {
    running = null;
    render();
    window.dispatchEvent(new Event('ka-idle'));
  }
}
async function remove(id) {
  if (running || !confirm('Xóa đề ' + names[id] + ' đã tải? Bài làm và điểm vẫn được giữ.')) return;
  running = new AbortController();
  render();
  $('pause').hidden = true;
  try {
    localStorage.removeItem(preference(id));
    const cache = await KA.store();
    const folder = new URL('./',new URL(packs[id][0][0],location.href)).href;
    for (const url of saved) {
      if (url.startsWith(folder)) {
        await cache.delete(url);
        saved.delete(url);
      }
    }
    $('status').textContent = 'Đã xóa đề ' + names[id] + ' trên thiết bị.';
  } catch {
    $('status').textContent = 'Chưa xóa xong. Hãy thử lại.';
  } finally {
    running = null;
    render();
    window.dispatchEvent(new Event('ka-idle'));
  }
}
$('pause').onclick = () => running?.abort();
$('all').onclick = () => download(ids);
$('all').disabled = true;
async function refresh() {
  $('connection').textContent = navigator.onLine ? 'Có mạng' : 'Đang ngoại tuyến';
  $('connection').classList.toggle('off',!navigator.onLine);
  if (running) return;
  try {
    const cache = await KA.store();
    const keys = await cache.keys();
    if (running) return;
    saved.clear();
    keys.forEach(req => saved.add(req.url));
    available = true;
    render();
    // Refresh individual papers already opened, plus all missing papers for subscribed subjects.
    const prior = new Set(keys.map(req => new URL(req.url).pathname));
    const updates = {};
    for (const id of ids) {
      const full = localStorage.getItem(preference(id));
      const rows = missing(id).filter(([path]) => full || prior.has(new URL(path,location.href).pathname));
      if (rows.length) updates[id] = rows;
    }
    const sync = Object.keys(updates);
    if (sync.length && navigator.onLine) await download(sync, updates);
    const current = new Map(entries.map(([path,sha]) => [new URL(path,location.href).pathname,KA.key(path,sha)]));
    for (const req of keys) {
      const latest = current.get(new URL(req.url).pathname);
      if (!latest || (latest !== req.url && saved.has(latest))) await cache.delete(req);
    }
  } catch {
    $('status').textContent = 'Không mở được kho đề. Kiểm tra quyền lưu dữ liệu và mở lại bằng HTTPS.';
  }
}
for (const event of ['online','offline','pageshow']) window.addEventListener(event,refresh);
