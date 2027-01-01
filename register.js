(() => {
  const tell = message => {
    const status = document.getElementById('shell');
    if (status) status.textContent = message;
  };
  if (!('serviceWorker' in navigator) || !isSecureContext) {
    tell('Cần HTTPS và trình duyệt hỗ trợ lưu ngoại tuyến.');
    return;
  }
  // Let the browser activate updates after all old tabs close, never reload an exam.
  navigator.serviceWorker.register('./sw.js', {updateViaCache:'none'}).then(reg => {
    const ready = () => tell(reg.waiting ?
      'Có bản mới. Đóng tất cả cửa sổ KA rồi mở lại để cập nhật.' :
      'Góc tự học và đề KA tự tạo đã sẵn sàng ngoại tuyến.');
    const track = () => {
      const worker = reg.installing;
      worker?.addEventListener('statechange', () => {
        if (worker.state === 'installed' && reg.active) ready();
        if (worker.state === 'redundant' && !reg.active) tell('Chưa lưu được ứng dụng. Kiểm tra mạng, dung lượng và mở lại KA.');
      });
    };
    track();
    reg.addEventListener('updatefound', track);
    navigator.serviceWorker.ready.then(ready);
    window.addEventListener('online', () => reg.update().catch(() => {}));
  }).catch(() => tell('Chưa xác nhận được bản ngoại tuyến. Hãy mở lại khi có mạng.'));
})();
