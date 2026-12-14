(function () {
  var BASE = "__BASE_PATH__";

  function asset(path) {
    var prefix = BASE ? (BASE.charAt(BASE.length - 1) === "/" ? BASE : BASE + "/") : "/";
    return prefix + String(path).replace(/^\//, "");
  }

  var amp = document.getElementById("amp");
  var audio = document.getElementById("bed");
  var quoteEl = document.getElementById("quote-line");
  var kickerEl = document.getElementById("quote-kicker");
  var STORAGE = "sv-audio";
  var wantSound = false;
  var playing = false;

  function setAmp(on) {
    amp.classList.toggle("is-on", on);
    amp.setAttribute("aria-pressed", on ? "true" : "false");
    amp.setAttribute("aria-label", on ? "Pause background music" : "Play background music");
    var label = amp.querySelector(".amp-label");
    if (label) label.textContent = on ? "On" : "Amp";
  }

  function remember(on) {
    try {
      localStorage.setItem(STORAGE, on ? "on" : "off");
    } catch (err) {
      /* private mode */
    }
  }

  function start() {
    audio.volume = 0.32;
    audio.loop = true;
    return audio.play().then(function () {
      playing = true;
      wantSound = true;
      remember(true);
      setAmp(true);
    });
  }

  function stop() {
    audio.pause();
    playing = false;
    wantSound = false;
    remember(false);
    setAmp(false);
  }

  amp.addEventListener("click", function () {
    if (playing) {
      stop();
      return;
    }
    start().catch(function () {
      setAmp(false);
    });
  });

  try {
    wantSound = localStorage.getItem(STORAGE) === "on";
  } catch (err) {
    wantSound = false;
  }

  if (wantSound) {
    setAmp(true);
    start().catch(function () {
      playing = false;
      var resume = function (event) {
        if (event && event.target && amp.contains(event.target)) return;
        start().catch(function () {});
      };
      window.addEventListener("pointerdown", resume, { once: true });
    });
  }

  function dayIndex(length) {
    var now = new Date();
    var day = Math.floor(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000);
    return ((day % length) + length) % length;
  }

  fetch(asset("data/quotes.json"))
    .then(function (res) {
      if (!res.ok) throw new Error("quotes");
      return res.json();
    })
    .then(function (quotes) {
      if (!Array.isArray(quotes) || !quotes.length) return;
      var item = quotes[dayIndex(quotes.length)];
      if (item.kicker) kickerEl.textContent = item.kicker;
      if (item.line) quoteEl.textContent = item.line;
    })
    .catch(function () {});

  var root = document.getElementById("video-root");
  var scriptLoaded = false;

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function loadEmbed() {
    if (scriptLoaded) return;
    scriptLoaded = true;
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.tiktok.com/embed.js";
    document.body.appendChild(script);
  }

  function renderVideos(data) {
    var handle = data && typeof data.handle === "string" && /^[A-Za-z0-9._]+$/.test(data.handle)
      ? data.handle
      : "soulsvitality";
    var videos = data && Array.isArray(data.videos) ? data.videos : [];
    var real = videos.filter(function (video) {
      return video && typeof video.id === "string" && /^\d{15,22}$/.test(video.id);
    });
    if (!real.length) return;

    var html = real
      .map(function (video) {
        var url = "https://www.tiktok.com/@" + handle + "/video/" + video.id;
        var caption = video.caption ? escapeHtml(video.caption) : "@" + handle;
        return (
          '<blockquote class="tiktok-embed" cite="' +
          url +
          '" data-video-id="' +
          video.id +
          '" style="max-width:605px;min-width:325px;">' +
          "<section><a target=\"_blank\" rel=\"noopener noreferrer\" href=\"" +
          url +
          '?refer=embed">' +
          caption +
          "</a></section></blockquote>"
        );
      })
      .join("");
    root.innerHTML = html;
    root.classList.add("has-videos");
  }

  var videosReady = fetch(asset("data/videos.json"))
    .then(function (res) {
      if (!res.ok) throw new Error("videos");
      return res.json();
    })
    .then(renderVideos)
    .catch(function () {});

  if ("IntersectionObserver" in window) {
    var seen = false;
    var observer = new IntersectionObserver(
      function (entries) {
        if (seen || !entries.some(function (entry) { return entry.isIntersecting; })) return;
        seen = true;
        observer.disconnect();
        videosReady.then(loadEmbed);
      },
      { rootMargin: "160px", threshold: 0.01 }
    );
    observer.observe(root);
  } else {
    videosReady.then(loadEmbed);
  }
})();
