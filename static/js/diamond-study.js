(() => {
  const viewer = document.querySelector("#diamond-viewer");
  const controls = viewer.querySelector(".diamond-controls");
  const play = viewer.querySelector("#diamond-play");
  const tilt = viewer.querySelector("#diamond-tilt");
  const light = viewer.querySelector("#diamond-light");
  const output = controls.querySelector("output");
  const stones = [...viewer.querySelectorAll(".diamond-stone")];
  let timer;
  let direction = 1;

  function draw() {
    const angle = tilt.valueAsNumber;
    output.value = angle.toFixed(1) + "°";
    for (const stone of stones) {
      const cut = stone.querySelector("select").selectedOptions[0];
      const img = stone.querySelector("img");
      const strip = timer || angle !== 0 || light.value === "dome";
      const url = cut.dataset[strip ? light.value : "still"];
      if (img.getAttribute("src") !== url) img.src = url;
      img.classList.toggle("diamond-strip", Boolean(strip));
      img.style.left = strip ? -100 * (10 + 2 * angle) + "%" : "0";
      img.alt = cut.text + " under " + light.selectedOptions[0].text.toLowerCase();
    }
  }

  function pause() {
    clearInterval(timer);
    timer = null;
    play.textContent = "Play tilt";
  }

  play.addEventListener("click", () => {
    if (timer) {
      pause();
      draw();
      return;
    }
    play.textContent = "Pause";
    timer = setInterval(() => {
      if (Math.abs(tilt.valueAsNumber) >= 5) direction = -Math.sign(tilt.valueAsNumber);
      tilt.valueAsNumber += 0.5 * direction;
      draw();
    }, 115);
    draw();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) pause();
  });
  tilt.addEventListener("input", () => {
    pause();
    draw();
  });
  light.addEventListener("change", draw);
  for (const stone of stones) {
    const select = stone.querySelector("select");
    select.disabled = false;
    select.addEventListener("change", draw);
  }
  controls.hidden = false;
  draw();
})();
