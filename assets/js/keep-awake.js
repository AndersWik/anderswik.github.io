/*
 * Keeps the screen of a phone on while somebody plays a game.
 *
 * A phone turns its screen off after some time without a touch. In most
 * games you touch the screen all the time, but in a tilt game, like Marble
 * Maze, you only turn the phone, and the screen goes dark while you play.
 *
 * This asks the browser for a screen wake lock while the player is active:
 * a touch, a click, a key, or a turn of the phone of a few degrees. After
 * IDLE_MINUTES with nothing, it lets the lock go, so a phone that lies on a
 * table with a game open can still sleep. The browser drops the lock when
 * the tab is hidden, so it asks again when the tab shows.
 *
 * The game layout (_layouts/game.html) loads it on every game page. A page
 * with "keep_awake: false" in its front matter does not get it, like the
 * screensavers, which keep the screen on themselves. Tools that you tilt,
 * the Bubble Level and the Compass, have it in the js list of their front
 * matter.
 */
(function () {
  if (!("wakeLock" in navigator)) return;

  const IDLE_MINUTES = 3;
  const TILT_DEGREES = 3;     // a smaller turn is only the noise of the sensor

  let lock = null;
  let asking = false;
  let lastActive = 0;
  let timer = null;
  let lastTilt = null;

  async function keepOn() {
    if (lock || asking || document.visibilityState !== "visible") return;
    asking = true;
    try {
      lock = await navigator.wakeLock.request("screen");
      lock.addEventListener("release", function () { lock = null; });
    } catch (e) {
      lock = null;          // low battery, or the browser says no: the game still works
    }
    asking = false;
  }

  function letGo() {
    if (lock) lock.release().catch(function () {});
    lock = null;
  }

  function idleCheck() {
    if (Date.now() - lastActive > IDLE_MINUTES * 60000) {
      letGo();
      clearInterval(timer);
      timer = null;
    }
  }

  function active() {
    lastActive = Date.now();
    keepOn();
    if (!timer) timer = setInterval(idleCheck, 15000);
  }

  for (const type of ["pointerdown", "touchstart", "keydown", "wheel"]) {
    document.addEventListener(type, active, { passive: true });
  }

  // Tilt games: a real turn of the phone counts as play. beta and gamma are
  // the tilt. alpha is the direction, for the Compass, which you hold flat
  // and turn. It goes from 0 to 360, so 359 and 1 are only 2 degrees apart.
  window.addEventListener("deviceorientation", function (event) {
    if (event.beta === null || event.gamma === null) return;
    const alpha = event.alpha === null ? 0 : event.alpha;
    if (lastTilt) {
      const around = Math.abs(alpha - lastTilt.alpha);
      const turn = Math.abs(event.beta - lastTilt.beta) + Math.abs(event.gamma - lastTilt.gamma)
        + Math.min(around, 360 - around);
      if (turn <= TILT_DEGREES) return;
    }
    lastTilt = { alpha: alpha, beta: event.beta, gamma: event.gamma };
    active();
  });

  document.addEventListener("visibilitychange", function () {
    if (document.visibilityState === "visible" && Date.now() - lastActive < IDLE_MINUTES * 60000) keepOn();
  });
})();
