/* NULLSECT admin: live markdown -> block preview for the post body editor.
   Zero dependencies. Mirrors the server-side conversion rules in md_body.py:
   ## heading, - list, ``` fence, > quote, --- hr, plain paragraph. */

(function () {
  "use strict";

  function cleanInline(text) {
    // Only single backticks are inline code. A ``` fence is a block marker,
    // and stripping it here produced "\bash" (backspace + "ash").
    return text
      .replace(/(?<!`)`([^`\n]+)`(?!`)/g, "$1")
      .replace(/\*\*([^*]+)\*\*/g, "$1")
      .replace(/\*([^*]+)\*/g, "$1")
      .replace(/(?<!\w)_([^_]+)_(?!\w)/g, "$1")
      .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
      .trim();
  }

  function escapeHtml(s) {
    return s
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  // Convert markdown text -> array of blocks (same rules as md_body.py)
  function markdownToBlocks(source) {
    var blocks = [];
    var lines = (source || "").replace(/\r\n/g, "\n").split("\n");
    var i = 0, n = lines.length;

    while (i < n) {
      var stripped = lines[i].trim();

      if (stripped.indexOf("```") === 0) {
        i += 1;
        var code = [];
        while (i < n && lines[i].trim().indexOf("```") !== 0) {
          code.push(lines[i]);
          i += 1;
        }
        i += 1;
        blocks.push({ t: "pre", v: code.join("\n") });
        continue;
      }
      if (stripped === "---" || stripped === "***" || stripped === "___") {
        blocks.push({ t: "hr" });
        i += 1;
        continue;
      }
      var m = stripped.match(/^(#{1,6})\s+(.*)$/);
      if (m) {
        var htext = cleanInline(m[2]);
        if (htext) blocks.push({ t: "h2", v: htext });
        i += 1;
        continue;
      }
      if (stripped.indexOf(">") === 0) {
        var q = [];
        while (i < n && lines[i].trim().indexOf(">") === 0) {
          q.push(lines[i].replace(/^\s*>\s?/, ""));
          i += 1;
        }
        var qtext = q
          .map(function (x) { return x.trim(); })
          .filter(Boolean)
          .join(" ");
        if (qtext) blocks.push({ t: "quote", v: qtext });
        continue;
      }
      if (/^\s*[-*+]\s+/.test(lines[i])) {
        var items = [];
        while (i < n && /^\s*[-*+]\s+/.test(lines[i])) {
          items.push(cleanInline(lines[i].replace(/^\s*[-*+]\s+/, "")));
          i += 1;
        }
        if (items.length) blocks.push({ t: "ul", items: items });
        continue;
      }
      if (!stripped) { i += 1; continue; }

      var para = [stripped];
      i += 1;
      while (i < n) {
        var nxt = lines[i].trim();
        if (
          !nxt ||
          nxt.indexOf("```") === 0 ||
          nxt.indexOf(">") === 0 ||
          /^#{1,6}\s+/.test(nxt) ||
          /^\s*[-*+]\s+/.test(lines[i]) ||
          nxt === "---" || nxt === "***" || nxt === "___"
        ) break;
        para.push(nxt);
        i += 1;
      }
      var ptext = cleanInline(para.join(" "));
      if (ptext) blocks.push({ t: "p", v: ptext });
    }
    return blocks;
  }

  // Render blocks to safe HTML for the preview pane
  function blocksToHtml(blocks) {
    if (!blocks.length) {
      return '<span class="ns-empty">// preview — type markdown on the left</span>';
    }
    return blocks
      .map(function (b) {
        switch (b.t) {
          case "h2":
            return "<h2>" + escapeHtml(b.v) + "</h2>";
          case "p":
            return "<p>" + escapeHtml(b.v) + "</p>";
          case "quote":
            return "<blockquote>" + escapeHtml(b.v) + "</blockquote>";
          case "pre":
            return "<pre><code>" + escapeHtml(b.v) + "</code></pre>";
          case "ul":
            return "<ul>" + b.items.map(function (it) {
              return "<li>" + escapeHtml(it) + "</li>";
            }).join("") + "</ul>";
          case "hr":
            return "<hr>";
          default:
            return "";
        }
      })
      .join("");
  }

  function initEditor(root) {
    var input = root.querySelector("[data-ns-input]");
    var preview = root.querySelector("[data-ns-preview]");
    var count = root.querySelector("[data-ns-count]");
    var toggle = root.querySelector("[data-ns-toggle]");
    var convert = root.querySelector("[data-ns-convert]");
    var bodyEl = root.querySelector("[data-ns-body]");
    if (!input) return;

    function refresh() {
      var blocks = markdownToBlocks(input.value);
      preview.innerHTML = blocksToHtml(blocks);
      count.textContent = blocks.length + " block" + (blocks.length === 1 ? "" : "s");
    }

    input.addEventListener("input", refresh);

    toggle.addEventListener("click", function () {
      bodyEl.classList.toggle("split-hidden");
      toggle.textContent = bodyEl.classList.contains("split-hidden")
        ? "preview: off"
        : "preview: on";
    });

    convert.addEventListener("click", function () {
      var blocks = markdownToBlocks(input.value);
      var json = JSON.stringify(blocks, null, 2);
      // show the exact JSON that will be stored on save
      preview.innerHTML =
        "<pre><code>" + escapeHtml(json) + "</code></pre>";
      setTimeout(refresh, 4000);
    });

    refresh();
  }

  function boot() {
    var editors = document.querySelectorAll("[data-ns-editor]");
    editors.forEach(initEditor);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();