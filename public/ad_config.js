/*
  КЕРУВАННЯ РЕКЛАМОЮ НА САЙТІ
  ---------------------------
  1. Коли отримаєте схвалення Google AdSense або партнерський банер:
     - Увімкніть рекламу: enabled: true
     - Якщо треба скрипт у <head> (наприклад, AdSense), вставте його в headAdScript.
     - Вставте HTML-код банера у потрібні поля: top, inArticle, bottom.
  2. Місця показу:
     - top: під шапкою на всіх сторінках (використовуйте рідко, щоб не дратувати)
     - inArticle: на сторінках інструментів після блоку з інструментом/перед FAQ
     - bottom: над футером на всіх сторінках
  3. Якщо enabled: false або поле порожнє — блок взагалі не показується.
*/
window.SITE_ADS = {
  enabled: false,
  headAdScript: "",
  top: "",
  inArticle: "",
  bottom: ""
};

(function(){
  var cfg = window.SITE_ADS || {};
  if (cfg.headAdScript) {
    var tmp = document.createElement('div');
    tmp.innerHTML = cfg.headAdScript;
    Array.prototype.slice.call(tmp.childNodes).forEach(function(n){ document.head.appendChild(n); });
  }
  if (!cfg.enabled) return;
  document.querySelectorAll('.ad-slot').forEach(function(slot){
    var key = slot.getAttribute('data-ad-slot');
    if (key && cfg[key]) {
      slot.innerHTML = cfg[key];
      if (window.adsbygoogle) {
        try { (adsbygoogle = window.adsbygoogle || []).push({}); } catch(e){}
      }
    }
  });
})();
