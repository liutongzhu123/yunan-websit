/**
 * site-render.js — 声明式数据绑定引擎
 *
 * 使用方式：
 * 1. 在页面引入 <script src="data/site-content.js"></script>
 * 2. 在页面引入 <script src="assets/js/site-render.js"></script>
 * 3. 给需要绑定的元素添加 data-bind="path.to.field" 属性
 *
 * 支持的属性：
 *   data-bind="path"          设置 textContent
 *   data-bind-html="path"     设置 innerHTML（支持 <br> 等）
 *   data-bind-src="path"      设置 src 属性
 *   data-bind-href="path"     设置 href 属性
 *   data-bind-list="path"     重复渲染子元素（基于 template）
 *   data-bind-stats="path"    渲染统计数字列表
 *   data-bind-visible="path"  根据值是否为真显示/隐藏
 */

(function() {
  'use strict';

  // 基础数据来自静态 JS 文件
  var D = window.SITE_DATA || {};

  // 仅当 localStorage 草稿比服务器数据更新时才使用（防止旧草稿覆盖已保存到服务器的新数据）
  try {
    var draft = localStorage.getItem('site_data_draft');
    if (draft) {
      var draftData = JSON.parse(draft);
      if (draftData && typeof draftData === 'object') {
        var serverDate = (D.meta && D.meta.lastUpdated) ? String(D.meta.lastUpdated) : '';
        var draftDate = (draftData.meta && draftData.meta.lastUpdated) ? String(draftData.meta.lastUpdated) : '';
        // 只有草稿时间 >= 服务器时间时才使用（admin 未保存的编辑应即时预览；已保存后 draft 被清除则走服务器）
        if (!serverDate || draftDate >= serverDate) {
          D = draftData;
        }
      }
    }
  } catch(e) { /* localStorage 不可用时静默忽略 */ }

  /**
   * 安全获取深层路径的值
   * 支持： "services.hero.title" 和 "services.overview[0].title"
   */
  function getPath(path) {
    if (!path) return '';
    // 匹配点号分隔 + 可选的 [数字] 数组索引
    var parts = path.match(/[^.[\]]+/g) || [];
    var val = D;
    for (var i = 0; i < parts.length; i++) {
      if (val == null) return '';
      var key = parts[i];
      // 如果是纯数字，当作数组索引处理
      if (/^\d+$/.test(key)) {
        key = parseInt(key, 10);
      }
      val = val[key];
    }
    return val != null ? val : '';
  }

  /**
   * 应用全局绑定
   */
  function applyBindings(root) {
    root = root || document;

    // 简单文本绑定
    var textEls = root.querySelectorAll('[data-bind]');
    for (var i = 0; i < textEls.length; i++) {
      var el = textEls[i];
      var path = el.getAttribute('data-bind');
      if (path && el.getAttribute('data-bind-list') == null && el.getAttribute('data-bind-stats') == null) {
        el.textContent = getPath(path);
      }
    }

    // HTML 绑定（支持 <br> 等标签）
    var htmlEls = root.querySelectorAll('[data-bind-html]');
    for (var j = 0; j < htmlEls.length; j++) {
      var hel = htmlEls[j];
      var hpath = hel.getAttribute('data-bind-html');
      if (hpath) hel.innerHTML = getPath(hpath);
    }

    // src 属性绑定
    var srcEls = root.querySelectorAll('[data-bind-src]');
    for (var k = 0; k < srcEls.length; k++) {
      var sel = srcEls[k];
      var spath = sel.getAttribute('data-bind-src');
      if (spath) sel.src = getPath(spath);
    }

    // href 属性绑定
    var hrefEls = root.querySelectorAll('[data-bind-href]');
    for (var l = 0; l < hrefEls.length; l++) {
      var hel2 = hrefEls[l];
      var hapath = hel2.getAttribute('data-bind-href');
      if (hapath) hel2.href = getPath(hapath);
    }

    // 可见性绑定
    var visEls = root.querySelectorAll('[data-bind-visible]');
    for (var m = 0; m < visEls.length; m++) {
      var vel = visEls[m];
      var vpath = vel.getAttribute('data-bind-visible');
      if (vpath) vel.style.display = getPath(vpath) ? '' : 'none';
    }

    // 统计列表绑定
    var statsContainers = root.querySelectorAll('[data-bind-stats]');
    for (var n = 0; n < statsContainers.length; n++) {
      var sc = statsContainers[n];
      var statPath = sc.getAttribute('data-bind-stats');
      var stats = getPath(statPath);
      if (Array.isArray(stats)) {
        sc.innerHTML = '';
        for (var si = 0; si < stats.length; si++) {
          var s = stats[si];
          var div = document.createElement('div');
          div.innerHTML = '<div class="stat-value">' + s.value + (s.suffix || '') + '</div><div class="stat-label">' + s.label + '</div>';
          sc.appendChild(div);
        }
      }
    }

    // 列表绑定 (基于 template 元素)
    var listContainers = root.querySelectorAll('[data-bind-list]');
    for (var p = 0; p < listContainers.length; p++) {
      var lc = listContainers[p];
      var listPath = lc.getAttribute('data-bind-list');
      var template = lc.querySelector('template');
      if (!template) continue;
      var items = getPath(listPath);
      if (!Array.isArray(items)) continue;
      // 清除除了 template 以外的现有内容
      var children = lc.children;
      for (var ci = children.length - 1; ci >= 0; ci--) {
        if (children[ci].tagName !== 'TEMPLATE') {
          lc.removeChild(children[ci]);
        }
      }
      // 从 template 克隆
      var tplHTML = template.innerHTML;
      for (var li = 0; li < items.length; li++) {
        var item = items[li];
        var cloneHTML = tplHTML.replace(/\{\{([^}]+)\}\}/g, function(_, key) {
          var keys = key.trim().split('.');
          var v = item;
          for (var kk = 0; kk < keys.length; kk++) {
            v = v ? v[keys[kk]] : '';
          }
          return v != null ? v : '';
        });
        var wrapper = document.createElement('div');
        wrapper.innerHTML = cloneHTML;
        while (wrapper.firstChild) {
          lc.appendChild(wrapper.firstChild);
        }
      }
    }
  }

  // 页面加载完成后应用绑定
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function() { applyBindings(); });
  } else {
    applyBindings();
  }

  // 导出给外部使用
  window.SiteRender = {
    get: getPath,
    apply: applyBindings,
    data: D
  };
})();
