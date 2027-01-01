(() => {
  const tell = message => {
    const status = document.getElementById('shell');
    if (status) status.textContent = message;
  };
  if (!('serviceWorker' in navigator) || !isSecureContext) {
    tell('Cần HTTPS và trình duyệt hỗ trợ lưu ngoại tuyến.');
    return;
  }
  const home = document.getElementById('build');
  const idle = () => home && !document.querySelector('dialog[open]') &&
    !document.body.hasAttribute('data-downloading') && document.visibilityState === 'visible';
  let controller = navigator.serviceWorker.controller;
  let switched = false;
  function apply(reg) {
    if (!idle()) return;
    if (switched) location.reload();
    else if (reg.waiting) reg.waiting.postMessage('activate-home');
  }
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    const wasControlled = !!controller;
    controller = navigator.serviceWorker.controller;
    if (wasControlled && home) {
      switched = true;
      if (idle()) location.reload();
    }
  });
  navigator.serviceWorker.register('./sw.js', {updateViaCache:'none'}).then(reg => {
    const ready = () => {
      tell(reg.waiting ?
        'Có bản mới. Quay về trang chủ và đóng các cửa sổ KA khác để cập nhật.' :
        'Góc tự học và đề KA tự tạo đã sẵn sàng ngoại tuyến.');
      apply(reg);
    };
    const track = () => {
      const worker = reg.installing;
      worker?.addEventListener('statechange', () => {
        if (worker.state === 'installed' && reg.active) setTimeout(ready, 100);
        if (worker.state === 'redundant' && !reg.active) tell('Chưa lưu được ứng dụng. Kiểm tra mạng, dung lượng và mở lại KA.');
      });
    };
    track();
    reg.addEventListener('updatefound', track);
    navigator.serviceWorker.ready.then(ready);
    const check = () => {
      apply(reg);
      if (home && navigator.onLine && !reg.waiting && !reg.installing)
        reg.update().catch(() => {});
    };
    window.addEventListener('online',check);
    document.addEventListener('visibilitychange', () => {if (!document.hidden) check()});
    document.addEventListener('close', () => apply(reg),true);
    window.addEventListener('ka-idle', () => apply(reg));
    if (home) {
      if (controller) check();
      setInterval(() => { if (reg.waiting || switched) apply(reg); }, 15000);
    }
  }).catch(() => tell('Chưa xác nhận được bản ngoại tuyến. Hãy mở lại khi có mạng.'));
})();
