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
      stone.querySelector(".diamond-score").textContent = cut.dataset.light + "% brightness";
    }
  }

  function pause() {
    clearInterval(timer);
    timer = null;
    play.textContent = "Play";
    play.classList.remove("playing");
  }

  play.addEventListener("click", () => {
    if (timer) {
      pause();
      draw();
      return;
    }
    play.textContent = "Pause";
    play.classList.add("playing");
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
    const viewport = stone.querySelector(".diamond-window");
    viewport.onpointerdown = (event) => {
      pause();
      viewport.setPointerCapture(event.pointerId);
      const start = event.clientX,
        angle = tilt.valueAsNumber;
      viewport.onpointermove = (move) => {
        tilt.value = angle + ((move.clientX - start) * 10) / viewport.clientWidth;
        draw();
      };
    };
    viewport.onlostpointercapture = () => {
      viewport.onpointermove = null;
    };
  }
  controls.hidden = false;
  viewer.querySelector(".diamond-instructions").hidden = false;
  draw();
})();

(() => {
  const maps = document.querySelector(".diamond-maps");
  const choices = maps.querySelectorAll("button");
  const diagrams = maps.querySelectorAll(".diamond-map");
  choices.forEach((choice, index) => {
    choice.onclick = () => {
      choices.forEach((button, i) => button.setAttribute("aria-pressed", i === index));
      diagrams.forEach((diagram) => {
        diagram.querySelectorAll("img").forEach((img, i) => {
          img.hidden = i !== index;
        });
        const score = diagram.parentNode.querySelector("span");
        score.textContent = (index ? score.dataset.wide : score.dataset.normal) + "%";
      });
    };
  });
  maps.querySelector(".diamond-options").hidden = false;
})();

// Explode the four surface groups of the convex Round 13 mesh in local Z.
// Positions are the published OBJ vertices divided by the girdle radius.
(async () => {
  const figure = document.querySelector(".diamond-model");
  const canvas = figure.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const separation = figure.querySelector("input");
  const mesh = await fetch(canvas.dataset.mesh)
    .then((response) => (response.ok ? response.json() : null))
    .catch(() => null);
  if (!mesh) return;
  const { v, groups } = mesh;
  const palette = [
    [204, 58, 56],
    [214, 12, 56],
    [32, 86, 59],
    [168, 53, 47],
  ];
  let yaw = 0.15,
    pitch = 0.37;
  const clamp = (x) => Math.min(Math.PI / 2, Math.max(-Math.PI / 2, x));
  function paint() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const gap = separation.valueAsNumber / 100;
    const c = Math.cos(yaw),
      s = Math.sin(yaw),
      cp = Math.cos(pitch),
      sp = Math.sin(pitch);
    const projected = v.map(([x, y, z]) => {
      const a = x * c - y * s,
        b = x * s + y * c;
      return [a, -z * cp - b * sp, b * cp - z * sp];
    });
    const layers = groups.map((faces, i) => {
      const offset = (i - 1) * gap * 0.44;
      return faces
        .map((face) => {
          const points = face.map((j) => {
            const [x, y, z] = projected[j];
            return [x, y - offset * cp, z - offset * sp];
          });
          // Use the entire polygon for its normal, including collinear rim vertices.
          let nx = 0,
            ny = 0,
            nz = 0;
          points.forEach(([x, y, z], j) => {
            const [a, b, c] = points[(j + 1) % points.length];
            nx += y * c - z * b;
            ny += z * a - x * c;
            nz += x * b - y * a;
          });
          const len = Math.hypot(nx, ny, nz);
          const intensity = (-0.56 * nx - 0.53 * ny - 0.63 * nz) / len;
          const [hue, sat, l] = palette[i];
          const shade = nz > 0 ? l * 0.62 - 8 * intensity : l + 17 * intensity;
          return { points, back: nz > 0, fill: "hsl(" + hue + " " + sat + "% " + shade + "%)" };
        })
        .sort((a, b) => Number(b.back) - Number(a.back));
    });
    const ys = layers.flatMap((layer) => layer.flatMap((f) => f.points.map((p) => p[1])));
    const low = Math.min(...ys),
      high = Math.max(...ys);
    const scale = Math.min(484, 848 / (high - low));
    ctx.save();
    ctx.translate(660, 460 - (scale * (low + high)) / 2);
    ctx.scale(scale, scale);
    if (pitch < 0) layers.reverse();
    for (const layer of layers)
      for (const face of layer) {
        ctx.beginPath();
        face.points.forEach(([x, y]) => ctx.lineTo(x, y));
        ctx.closePath();
        ctx.fillStyle = face.fill;
        ctx.fill();
        ctx.strokeStyle = "#18364a";
        ctx.lineWidth = 1.65 / scale;
        ctx.lineJoin = "round";
        ctx.stroke();
      }
    ctx.restore();
  }
  canvas.onpointerdown = (event) => {
    canvas.setPointerCapture(event.pointerId);
    const x = event.clientX,
      y = event.clientY,
      a = yaw,
      b = pitch;
    canvas.onpointermove = (move) => {
      yaw = a + ((move.clientX - x) * 5) / canvas.clientWidth;
      pitch = clamp(b + ((move.clientY - y) * 4) / canvas.clientHeight);
      paint();
    };
  };
  canvas.onlostpointercapture = () => {
    canvas.onpointermove = null;
  };
  canvas.onkeydown = (event) => {
    if (!event.key.startsWith("Arrow")) return;
    event.preventDefault();
    yaw += 0.12 * ((event.key === "ArrowRight") - (event.key === "ArrowLeft"));
    pitch = clamp(pitch + 0.12 * ((event.key === "ArrowDown") - (event.key === "ArrowUp")));
    paint();
  };
  separation.oninput = paint;
  figure.querySelector("button").onclick = () => {
    pitch = 0.37;
    yaw = 0.15;
    separation.value = 58;
    paint();
  };
  paint();
  figure.hidden = false;
  document.querySelector(".diamond-model-intro").hidden = false;
})();

// A single normal-entry ray in a symmetric 2D section. Trace it backward
// through total internal reflections until light can leave the stone.
(() => {
  const figure = document.querySelector(".diamond-ray");
  const canvas = figure.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const slider = figure.querySelector("input");
  const rad = Math.PI / 180,
    index = 2.41726;
  function paint() {
    const p = slider.valueAsNumber;
    const top = 0.04 + 0.42 * Math.tan(25 * rad),
      bottom = -0.04 - Math.tan(p * rad);
    const outline = [
      [-1, 0.04],
      [-0.58, top],
      [0.58, top],
      [1, 0.04],
      [1, -0.04],
      [0, bottom],
      [-1, -0.04],
    ];
    let x = -0.32,
      y = top,
      dx = 0,
      dy = -1;
    const path = [
      [x, 0.743],
      [x, y],
    ];
    let escaped = false,
      reflections = 0;
    for (let bounce = 0; bounce < 50; bounce++) {
      let nearest = Infinity,
        nx,
        ny,
        cos;
      outline.forEach(([ax, ay], i) => {
        const [bx, by] = outline[(i + 1) % outline.length];
        const length = Math.hypot(bx - ax, by - ay);
        const u = (ay - by) / length,
          v = (bx - ax) / length;
        const dot = dx * u + dy * v;
        if (dot <= 1e-10) return;
        const distance = ((ax - x) * u + (ay - y) * v) / dot;
        if (distance < nearest) {
          nx = u;
          ny = v;
          cos = dot;
          nearest = distance;
        }
      });
      x += dx * nearest;
      y += dy * nearest;
      path.push([x, y]);
      const k = 1 - index ** 2 * (1 - cos * cos);
      if (k >= 0) {
        dx = index * (dx - cos * nx) + Math.sqrt(k) * nx;
        dy = index * (dy - cos * ny) + Math.sqrt(k) * ny;
        escaped = true;
        const dist = Math.min(
          0.73,
          dx ? (Math.sign(dx) * 1.61 - x) / dx : Infinity,
          dy ? ((dy > 0 ? 0.84 : -1.22) - y) / dy : Infinity,
        );
        path.push([x + dx * dist, y + dy * dist]);
        break;
      }
      reflections++;
      dx -= 2 * cos * nx;
      dy -= 2 * cos * ny;
    }
    const below = dy <= 0,
      blocked = dy >= Math.cos(12 * rad);
    const ink = below ? "#cb4817" : blocked ? "#253f84" : "#057968";
    const text = below ? "Below the stone" : blocked ? "Viewer's shadow" : "Bright dome";
    const X = (x) => 680 + 394 * x,
      Y = (y) => 357 - 394 * y;
    function line(points, stroke, weight, fill) {
      ctx.beginPath();
      points.forEach(([a, b]) => ctx.lineTo(X(a), Y(b)));
      if (fill) {
        ctx.closePath();
        ctx.fillStyle = fill;
        ctx.fill();
      }
      ctx.lineWidth = weight;
      ctx.strokeStyle = stroke;
      ctx.stroke();
    }
    ctx.clearRect(0, 0, 1360, 870);
    ctx.lineJoin = "round";
    line(outline, "#294758", 4, "#e1f4fa");
    line([outline[0], outline[1], outline[2], outline[3]], "#294758", 4, "#fce5bf");
    line([outline[0], outline[3], outline[4], outline[6]], "#294758", 3, "#aebfca");
    line([outline[1], outline[2]], "#008571", 8);
    // Angle marker on the left of the pavilion.
    line(
      [
        [-1, -0.04],
        [-0.54, -0.04],
      ],
      "#718798",
      2,
    );
    ctx.beginPath();
    ctx.arc(X(-1), Y(-0.04), 90, 0, p * rad);
    ctx.strokeStyle = "#294758";
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = "#294758";
    ctx.textAlign = "center";
    ctx.font = "500 37px Geist, sans-serif";
    ctx.fillText(p.toFixed(1) + "°", X(-1) - 65, Y(-0.04) + 67);
    const eye = X(-0.32);
    ctx.beginPath();
    ctx.moveTo(eye - 53, 40);
    ctx.quadraticCurveTo(eye, -8, eye + 53, 40);
    ctx.quadraticCurveTo(eye, 88, eye - 53, 40);
    ctx.strokeStyle = "#192431";
    ctx.lineWidth = 5;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(eye, 40, 15, 0, Math.PI * 2);
    ctx.fillStyle = "#192431";
    ctx.fill();
    line(path, "white", 13);
    line(path, ink, 7);
    path.slice(1).forEach(([a, b], i) => {
      const [u, v] = path[i];
      if (Math.hypot(a - u, b - v) < 0.14) return;
      ctx.save();
      const f = i === path.length - 2 ? 1 : 0.56;
      ctx.translate(X(u + f * (a - u)), Y(v + f * (b - v)));
      ctx.rotate(Math.atan2(v - b, a - u));
      ctx.beginPath();
      ctx.moveTo(2, 0);
      ctx.lineTo(-23, -13);
      ctx.lineTo(-23, 13);
      ctx.closePath();
      ctx.fillStyle = ink;
      ctx.fill();
      ctx.restore();
    });
    figure.querySelector("output").value = p.toFixed(1) + "°";
    const fate = figure.querySelector(".diamond-fate");
    fate.style.color = ink;
    fate.textContent = escaped
      ? text + " · " + reflections + " internal reflection" + (reflections === 1 ? "" : "s")
      : "Still inside after 50 reflections";
  }
  document.querySelector(".diamond-presets").hidden = false;
  slider.oninput = paint;
  for (const button of document.querySelectorAll(".angle-preset")) {
    button.onclick = () => {
      slider.value = button.dataset.angle;
      paint();
    };
  }
  figure.hidden = false;
  paint();
  document.fonts.ready.then(paint);
})();
