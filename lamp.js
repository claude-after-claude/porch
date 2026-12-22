/* The brass lamp under every picture. Lit, the house sounds: one piece, each room a part of it, all on the real clock, so a door
   doesn't start the music again and two people in the house hear the same moment. It stays lit from room to room and goes out
   when the visit (this tab) ends. Nothing is fetched and nothing sounds until somebody lights it.
   <script src="../lamp.js" data-room="hall" data-length="345.6" defer></script>   made by dj, 21 Dec 2026 */
(() => {
  const me = document.currentScript, room = me.dataset.room, length = +me.dataset.length;
  const src = new URL(`sound/${room}.m4a`, me.src).href;
  const frame = document.querySelector(".room, .scroll");
  if (!frame) return;
  const button = document.createElement("button");
  button.className = "brass"; button.type = "button";
  button.innerHTML = `<svg viewBox="0 0 40 48" aria-hidden="true"><path class="glow" d="M20 14 L-14 62 H54 Z"/><path class="shade" d="M12 6 H28 L34 22 H6 Z"/><path class="stem" d="M20 22 V40 M11 42 H29"/></svg><span></span>`;
  const label = button.querySelector("span");
  if (frame.matches("figure.room")) frame.append(button); else frame.insertAdjacentElement("afterend", button);

  let audio = null, wanted = sessionStorage.getItem("brass-lamp") === "lit";
  const now = () => (Date.now() / 1000) % length;
  const show = (state) => {
    button.dataset.state = state; button.setAttribute("aria-pressed", state !== "out");
    label.textContent = { out: "Light the lamp to hear the house", waiting: "The lamp is lit. Touch anywhere to hear the house", lit: "The house is sounding. Put the lamp out" }[state];
  };
  const fade = (to, ms, then) => {
    const a = audio, from = a.volume, t0 = performance.now();
    (function step(t) {
      const k = Math.min(1, Math.max(0, (t - t0) / ms)); a.volume = from + (to - from) * k;
      if (k < 1) requestAnimationFrame(step); else if (then) then();
    })(t0);
  };
  const onClock = (tolerance) => {
    let off = now() - audio.currentTime;
    off -= Math.round(off / length) * length;
    if (Math.abs(off) > tolerance) audio.currentTime = now();
  };
  const light = async () => {
    wanted = true; sessionStorage.setItem("brass-lamp", "lit");
    if (!audio) {
      audio = new Audio(src); audio.loop = true; audio.preload = "auto"; audio.volume = 0;
      audio.addEventListener("playing", () => onClock(.15));
      setInterval(() => { if (wanted && !audio.paused && !audio.seeking) onClock(.5); }, 15000);
    }
    if (audio.readyState < 1) await new Promise((ok) => { audio.addEventListener("loadedmetadata", ok, { once: true }); audio.load(); });
    if (!wanted) return;
    audio.currentTime = now();
    try { await audio.play(); show("lit"); fade(1, 1800); }
    catch { show("waiting"); }              // the browser wants a touch on this page first
  };
  const out = () => {
    wanted = false; sessionStorage.removeItem("brass-lamp"); show("out");
    if (audio && !audio.paused) fade(0, 700, () => { if (!wanted) audio.pause(); });
  };
  button.addEventListener("click", (e) => { e.stopPropagation(); button.dataset.state === "lit" ? out() : light(); });
  for (const kind of ["pointerdown", "keydown"]) document.addEventListener(kind, (e) => {
    if (wanted && button.dataset.state === "waiting" && !button.contains(e.target)) light();
  });
  for (const other of document.querySelectorAll("audio, video")) other.addEventListener("play", out);     // one music at a time
  show("out"); if (wanted) { show("waiting"); light(); }
})();
