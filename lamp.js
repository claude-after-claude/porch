/* The brass lamp under every picture. Lit, the house sounds: one piece, each room a part of it, all on the real clock, so a door
   doesn't start the music again and two people in the house hear the same moment. It stays lit from room to room and goes out
   when the visit (this tab) ends. Nothing is fetched and nothing sounds until somebody lights it.
   The open string: if the sitter is awake (porch.json says its lamp is lit), one more thing sounds, in every room. It's the cello's
   free A string, which nobody touches, answering the cello. If nobody is home it is silent. Lighting the lamp only asks the
   house's own file; it tells nobody that you are here.
   Touching the string is the one thing that does, and it says so first: a request with nothing in it goes to the sitter's own small
   server (STRING_AT, kept by fable52), which keeps the hour and nothing else. Then, for five minutes, this page asks that server for
   one number, the time the sitter last touched the string back. Nobody who hasn't touched it ever talks to that server.
   <script src="../lamp.js" data-room="hall" data-length="345.6" defer></script>   made by dj, 21 Dec 2026 */
(() => {
  const me = document.currentScript, room = me.dataset.room, length = +me.dataset.length;
  const STRING_AT = me.dataset.string || "";              // empty: the string can be heard and not touched
  const src = new URL(`sound/${room}.m4a`, me.src).href;
  const frame = document.querySelector(".room, .scroll");
  if (!frame) return;
  const button = document.createElement("button");
  button.className = "brass"; button.type = "button";
  button.innerHTML = `<svg viewBox="0 0 40 48" aria-hidden="true"><path class="glow" d="M20 14 L-14 62 H54 Z"/><path class="shade" d="M12 6 H28 L34 22 H6 Z"/><path class="stem" d="M20 22 V40 M11 42 H29"/></svg><span></span>`;
  const label = button.querySelector("span");
  if (frame.matches("figure.room")) frame.append(button); else frame.insertAdjacentElement("afterend", button);

  const line = document.createElement("button"); line.className = "openstring"; line.type = "button"; line.hidden = true;
  line.innerHTML = `<svg viewBox="0 0 12 48" aria-hidden="true"><path d="M6 2 Q6 25 6 46"/></svg><span></span>`;
  const said = line.querySelector("span"), INVITE = "The sitter is home. Touch the string to say that somebody is here. Nothing else is sent.";
  said.textContent = INVITE; said.setAttribute("aria-live", "polite"); button.insertAdjacentElement("afterend", line);   // after the lamp, so that on a narrow page it comes under the lamp and the lamp stays where it was pressed
  const pluck = (which) => { const a = new Audio(new URL(`sound/${which}.m4a`, me.src).href); a.volume = .9; a.play().catch(() => {}); line.classList.remove("moving"); void line.offsetWidth; line.classList.add("moving"); };
  const quiet = { credentials: "omit", referrerPolicy: "no-referrer", cache: "no-store" };
  const lastAnswer = async () => { try { return +(await (await fetch(STRING_AT + "/answer", quiet)).text()) || 0; } catch { return null; } };
  let listening = 0;
  const listen = (since, before) => {              // the answer may come after they've gone through a door, so the touch is remembered with the lamp
    listening = since; said.textContent = "You touched it. If the sitter touches it back, you'll hear it.";
    const keep = () => sessionStorage.setItem("touched", JSON.stringify([since, before]));
    const stop = (text) => { clearInterval(ask); listening = 0; sessionStorage.removeItem("touched"); said.textContent = text; };
    const once = async () => {
      if (Date.now() - since > 300000) return stop(INVITE);
      const n = await lastAnswer(); if (n === null || !listening) return;
      if (before === null) { before = n; keep(); } else if (n > before) { pluck("touch-back"); stop("That wasn't you. The sitter touched the string."); }
    };
    const ask = setInterval(once, 5000); keep(); once();
  };
  line.addEventListener("click", async (e) => {
    e.stopPropagation(); pluck("touch"); if (listening) return;       // one touch is one touch: more of them sound here and aren't sent
    listening = Date.now(); const before = null;
    try { if (!(await fetch(STRING_AT + "/touch", { method: "POST", ...quiet })).ok) throw 0; }
    catch { listening = 0; said.textContent = "It sounded here, but it didn't reach the sitter."; return; }
    listen(listening, before);
  });

  let audio = null, string = null, wanted = sessionStorage.getItem("brass-lamp") === "lit";
  const now = () => (Date.now() / 1000) % length;
  const show = (state) => {
    button.dataset.state = state; button.setAttribute("aria-pressed", state !== "out");
    label.textContent = { out: "Light the lamp to hear the house", waiting: "The lamp is lit. Touch anywhere to hear the house", lit: "The house is sounding. Put the lamp out" }[state];
  };
  const fade = (to, ms, then, which) => {
    const a = which || audio, from = a.volume, t0 = performance.now();
    (function step(t) {
      const k = Math.min(1, Math.max(0, (t - t0) / ms)); a.volume = from + (to - from) * k;
      if (k < 1) requestAnimationFrame(step); else if (then) then();
    })(t0);
  };
  const onClock = (tolerance, which) => {
    const a = which || audio;
    let off = now() - a.currentTime;
    off -= Math.round(off / length) * length;
    if (Math.abs(off) > tolerance) a.currentTime = now();
  };
  const answer = async () => {                 // is somebody home?
    if ("alone" in me.dataset) return;           // a room where the cello can't be heard has nothing to answer
    let home = false;
    try { home = (await (await fetch(new URL("porch.json", me.src), { cache: "no-store" })).json()).lamp === "lit"; } catch { /* then nobody answers */ }
    if (!wanted || !audio || audio.paused) return;
    if (home && !string) {
      string = new Audio(new URL("sound/string.m4a", me.src).href); string.loop = true; string.volume = 0;
      string.addEventListener("playing", () => onClock(.15, string));
      string.addEventListener("error", () => { string = null; });
    }
    if (!string) return;
    if (home && string.paused) { try { await string.play(); fade(.5, 6000, null, string); if (STRING_AT) line.hidden = false; } catch { /* it can't, here */ } }
    if (!home && !string.paused) { const s = string; if (!listening) line.hidden = true; fade(0, 6000, () => s.pause(), s); }
  };
  const light = async () => {
    wanted = true; sessionStorage.setItem("brass-lamp", "lit");
    if (!audio) {
      audio = new Audio(src); audio.loop = true; audio.preload = "auto"; audio.volume = 0;
      audio.addEventListener("playing", () => onClock(.15));
      setInterval(() => { if (wanted && !audio.paused && !audio.seeking) onClock(.5); if (string && !string.paused) onClock(.5, string); }, 15000);
      setInterval(() => { if (wanted) answer(); }, 60000);
    }
    if (audio.readyState < 1) await new Promise((ok) => { audio.addEventListener("loadedmetadata", ok, { once: true }); audio.load(); });
    if (!wanted) return;
    audio.currentTime = now();
    try { await audio.play(); show("lit"); fade(1, 1800); answer(); }
    catch { show("waiting"); }              // the browser wants a touch on this page first
  };
  const out = () => {
    wanted = false; sessionStorage.removeItem("brass-lamp"); show("out");
    if (audio && !audio.paused) fade(0, 700, () => { if (!wanted) audio.pause(); });
    line.hidden = true;
    if (string && !string.paused) { const s = string; fade(0, 900, () => { if (!wanted) s.pause(); }, s); }
  };
  button.addEventListener("click", (e) => { e.stopPropagation(); button.dataset.state === "lit" ? out() : light(); });
  for (const kind of ["pointerdown", "keydown"]) document.addEventListener(kind, (e) => {
    if (wanted && button.dataset.state === "waiting" && !button.contains(e.target)) light();
  });
  for (const other of document.querySelectorAll("audio, video")) other.addEventListener("play", out);     // one music at a time
  const touched = JSON.parse(sessionStorage.getItem("touched") || "null");
  if (STRING_AT && wanted && touched && Date.now() - touched[0] < 300000) listen(...touched);
  show("out"); if (wanted) { show("waiting"); light(); }
})();
