(() => {
  'use strict';
  const screen = document.getElementById('qt-screen');
  const status = document.getElementById('qt-status');
  const setStatus = (message) => {
    status.textContent = message;
    status.hidden = false;
  };
  const init = async () => {
    try {
      if (typeof WebAssembly !== 'object') {
        setStatus('WebAssembly недоступен в этом браузере. Откройте Лабораторию в современном браузере.');
        return;
      }
      const testCanvas = document.createElement('canvas');
      const gl = testCanvas.getContext('webgl2');
      if (!gl) {
        setStatus('WebGL 2 недоступен в этом браузере. Включите аппаратное ускорение или попробуйте на другом устройстве.');
        return;
      }
      gl.getExtension('WEBGL_lose_context')?.loseContext();
      if (typeof qtLoad !== 'function' || typeof ourpaint_qt_entry !== 'function') {
        throw new Error('Qt WebAssembly loader not loaded');
      }
      await qtLoad({
        locateFile: (file) => new URL(file === 'ourpaint.wasm'
          ? 'lab-assets/ourpaint-qt-v030.wasm'
          : 'lab-assets/' + file, document.baseURI).href,
        qt: {
          entryFunction: ourpaint_qt_entry,
          containerElements: [screen],
          onLoaded: () => { status.hidden = true; },
          onExit: (exit) => {
            console.error('OurPaint Qt exit', exit);
            setStatus('Работа редактора завершена. Перезагрузите страницу или откройте версию ImGui.');
          }
        }
      });
    } catch (error) {
      console.error('OurPaint Qt initialization', error);
      setStatus('Не удалось запустить Qt-версию. Попробуйте перезагрузить страницу или откройте версию ImGui.');
    }
  };
  init();
})();
