const $ = id => document.getElementById(id);
const names = {};
const books = {V:'v1', A:'anh', S:'su', D:'dia'};
for (const button of document.querySelectorAll('[data-subject]')) {
  const id = button.dataset.subject;
  names[id] = button.textContent.trim();
  $('course').add(new Option(names[id], id));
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
      $('course').value = id;
      promptText();
      show('tutor');
    };
    $('options').append(ai);
    show('subject');
  };
}
function promptText() {
  $('prompt').value = 'Em muốn ôn ' + names[$('course').value] + ' lớp 12 với KA theo sách Kết nối tri thức. Hãy hỏi em chủ đề muốn luyện, cho em làm từng câu và chữa sau khi em trả lời. Nếu không đọc được kho KA, hãy nói rõ.\nhttps://github.com/trongnguyen13/ka-on-thi-2027';
  $('copied').textContent = '';
}
$('course').onchange = promptText;
promptText();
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
async function download(selection) {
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
      const queue = missing(id);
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
      if (!missing(id).length) localStorage.setItem(preference(id),'yes');
    }
    $('status').textContent = failed ? 'Tải chưa xong. Kiểm tra mạng và dung lượng rồi tải tiếp.' :
      ctrl.signal.aborted ? 'Đã dừng. Các đề đã tải vẫn được giữ.' : 'Đã tải đủ các môn đã chọn.';
  } catch {
    $('status').textContent = 'Kiểm tra dung lượng trống và quyền lưu dữ liệu của KA.';
  } finally {
    running = null;
    render();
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
    for (const [path,sha] of packs[id]) {
      const url = KA.key(path,sha);
      if (saved.has(url)) { await cache.delete(url); saved.delete(url); }
    }
    $('status').textContent = 'Đã xóa đề ' + names[id] + ' trên thiết bị.';
  } catch {
    $('status').textContent = 'Chưa xóa xong. Hãy thử lại.';
  } finally {
    running = null;
    render();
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
    const sync = ids.filter(id => localStorage.getItem(preference(id)) && missing(id).length);
    if (sync.length && navigator.onLine) download(sync);
  } catch {
    $('status').textContent = 'Không mở được kho đề. Kiểm tra quyền lưu dữ liệu và mở lại bằng HTTPS.';
  }
}
for (const event of ['online','offline','pageshow']) window.addEventListener(event,refresh);
