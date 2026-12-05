const get = (id) => document.getElementById(id);
const pit = get('pit');
const ctx = pit.getContext('2d');
const terrainLayer = document.createElement('canvas');
terrainLayer.width = pit.width;
terrainLayer.height = pit.height;
const terrainCtx = terrainLayer.getContext('2d');
const angle = get('angle');
const minute = get('minute');
const play = get('play');
const names = { lower: 'Lower bench', west: 'West bench', crusher: 'Crusher', sump: 'Sump' };
const routeNames = { lower: 'Lower ramp', upper: 'Upper ramp', west: 'West road' };
const events = {
  dispatched: 'Truck dispatched', delivered: 'Ore delivered',
  dispatch_blocked: 'Dispatch blocked. Both ramps are closed.',
};
let project;
let screenPoints;
let timer;

async function load(url, type = 'json') {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Could not load ${url}`);
  return response[type]();
}

// The bundled Blender export contains one indexed triangle mesh with tightly packed float positions.
function readTerrain(buffer) {
  const view = new DataView(buffer);
  if (view.getUint32(0, true) !== 0x46546c67 || view.getUint32(4, true) !== 2) {
    throw new Error('Expected a glTF 2.0 binary terrain');
  }
  const jsonLength = view.getUint32(12, true);
  const model = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, jsonLength)));
  const node = model.nodes[model.scenes[model.scene].nodes[0]];
  const mesh = model.meshes[node.mesh].primitives[0];
  const base = 28 + jsonLength;
  const accessor = (index) => {
    const value = model.accessors[index];
    const block = model.bufferViews[value.bufferView];
    if (block.byteStride) throw new Error('Expected packed terrain vertices');
    return [value, base + (block.byteOffset || 0) + (value.byteOffset || 0)];
  };
  const [positions, start] = accessor(mesh.attributes.POSITION);
  const [indices, indexStart] = accessor(mesh.indices);
  if (positions.componentType !== 5126 || ![5123, 5125].includes(indices.componentType)) {
    throw new Error('Unsupported terrain mesh encoding');
  }
  const vertices = new Float32Array(buffer, start, positions.count * 3);
  const triangles = indices.componentType === 5123
    ? new Uint16Array(buffer, indexStart, indices.count)
    : new Uint32Array(buffer, indexStart, indices.count);
  return { vertices, triangles, baseHeight: node.extras.vertical_offset_m };
}

function polygon(context, points) {
  context.beginPath();
  context.moveTo(...points[0].slice(0, 2));
  for (const [x, y] of points.slice(1)) context.lineTo(x, y);
}

function drawTerrain(model) {
  const radians = Number(angle.value) * Math.PI / 180;
  const cos = Math.cos(radians);
  const sin = Math.sin(radians);
  project = (easting, height, southing) => {
    const x = easting - 1980;
    const z = southing - 1980;
    const depth = x * sin + z * cos;
    return [450 + (x * cos - z * sin) * .145, 284 + depth * .082 - height * .23, depth, height];
  };
  const points = [];
  for (let i = 0; i < model.vertices.length; i += 3) {
    points.push(project(model.vertices[i], model.vertices[i + 1], model.vertices[i + 2]));
  }
  const faces = [];
  for (let i = 0; i < model.triangles.length; i += 3) {
    const vertices = [...model.triangles.subarray(i, i + 3)].map((index) => points[index]);
    const depth = vertices.reduce((sum, p) => sum + p[2], 0);
    faces.push({ depth, vertices });
  }
  faces.sort((a, b) => a.depth - b.depth);
  terrainCtx.fillStyle = '#191f1a';
  terrainCtx.fillRect(0, 0, pit.width, pit.height);
  for (const { vertices } of faces) {
    const [a, b, c] = vertices;
    const level = 31 + Math.min(29, (a[3] + b[3] + c[3]) / 32);
    const slope = Math.max(-12, Math.min(12, (a[3] - b[3]) * .6));
    const colour = `hsl(45 17% ${level + slope}%)`;
    polygon(terrainCtx, vertices);
    terrainCtx.closePath();
    terrainCtx.fillStyle = colour;
    terrainCtx.strokeStyle = colour;
    terrainCtx.lineWidth = .7;
    terrainCtx.fill();
    terrainCtx.stroke();
  }
}

function show({ terrain, layout, model, plans }) {
  const bench = document.querySelector('input[name="bench"]:checked').value;
  const frame = plans.find((plan) => plan.bench === bench).frames[Number(minute.value)];
  const point = ([x, y]) => {
    const mx = 2 * Math.round(x / 2);
    const my = 2 * Math.round(y / 2);
    return project(x * terrain.step_m, terrain.height_m[my][mx] - model.baseHeight + 8, y * terrain.step_m);
  };
  ctx.drawImage(terrainLayer, 0, 0);
  const closed = { lower: frame.lower_flooded, upper: frame.upper_restricted, west: false };
  ctx.lineCap = 'round';
  for (const [route, coords] of Object.entries(layout.routes)) {
    polygon(ctx, coords.map(point));
    ctx.strokeStyle = closed[route] ? '#f29a86' : '#dcd9a8';
    ctx.lineWidth = route === bench ? 4 : 2.5;
    ctx.setLineDash(closed[route] ? [7, 5] : []);
    ctx.stroke();
  }
  ctx.setLineDash([]);
  if (frame.truck) {
    const { route, elapsed, duration } = frame.truck;
    const points = layout.routes[route].map(point);
    const segments = points.map((p, index) => index === 0 ? 0
      : Math.hypot(p[0] - points[index - 1][0], p[1] - points[index - 1][1]));
    let remaining = segments.reduce((sum, distance) => sum + distance, 0) * elapsed / duration;
    for (let i = 1; i < points.length; i++) {
      if (remaining > segments[i]) {
        remaining -= segments[i];
        continue;
      }
      const fraction = segments[i] ? remaining / segments[i] : 0;
      const [x, y] = points[i - 1].map((coordinate, axis) =>
        coordinate + (points[i][axis] - coordinate) * fraction);
      ctx.fillStyle = '#ffd57f';
      ctx.strokeStyle = '#182019';
      ctx.lineWidth = 2;
      ctx.fillRect(x - 6, y - 4, 12, 8);
      ctx.strokeRect(x - 6, y - 4, 12, 8);
      break;
    }
  }
  screenPoints = {};
  ctx.font = '600 15px system-ui';
  for (const [id, label] of Object.entries(names)) {
    const [x, y] = point(layout[id]);
    screenPoints[id] = [x, y];
    ctx.beginPath();
    ctx.arc(x, y, id === 'sump' ? 4 + Math.min(13, frame.stored_l / 30000) : 6, 0, Math.PI * 2);
    ctx.fillStyle = id === 'sump' ? '#7bd4e8' : id === bench ? '#ffca72' : '#f0efe5';
    ctx.fill();
    ctx.strokeStyle = '#182019';
    ctx.lineWidth = 4;
    ctx.textAlign = id === 'lower' ? 'right' : 'left';
    const labelX = x + (id === 'lower' ? -10 : 10);
    ctx.strokeText(label, labelX, y - 7);
    ctx.fillText(label, labelX, y - 7);
  }
  get('clock').value = `${minute.value.padStart(2, '0')} / 60`;
  minute.setAttribute('aria-valuetext', `Minute ${minute.value} of 60`);
  get('water').textContent = `${frame.stored_l.toLocaleString('en-ZA')} L`;
  get('tonnes').textContent = `${frame.tonnes} t`;
  get('gold').textContent = `${frame.recovered_mg / 1000} g`;
  get('event').textContent = [events[frame.event], frame.access_lost ? 'Lower bench exit unavailable.' : ''].filter(Boolean).join(' ');
  get('access').replaceChildren(...Object.entries(routeNames).map(([id, label]) => {
    const item = document.createElement('li');
    item.textContent = `${label} · ${closed[id] ? 'closed' : 'open'}`;
    return item;
  }));
  if (frame.truck && !frame.event) {
    get('event').textContent = `Truck on ${routeNames[frame.truck.route].toLowerCase()}.`;
  }
}

function stop() {
  clearInterval(timer);
  timer = undefined;
  play.textContent = 'Play';
}

try {
  const [mesh, terrain, layout, trace] = await Promise.all([
    load('../map-data/synthetic-pit.glb', 'arrayBuffer'), load('../map-data/synthetic-pit.json'),
    load('../fixtures/layout.json'), load('../out/shift.json'),
  ]);
  const data = { model: readTerrain(mesh), terrain, layout, plans: trace.plans };
  const update = () => show(data);
  const redraw = () => {
    drawTerrain(data.model);
    angle.setAttribute('aria-valuetext', `${angle.value} degrees`);
    update();
  };
  redraw();
  for (const control of [get('benches'), play, angle, minute]) control.disabled = false;
  get('benches').addEventListener('change', update);
  angle.addEventListener('input', redraw);
  minute.addEventListener('input', () => { stop(); update(); });
  pit.addEventListener('click', (event) => {
    const bounds = pit.getBoundingClientRect();
    const x = (event.clientX - bounds.left) * pit.width / bounds.width;
    const y = (event.clientY - bounds.top) * pit.height / bounds.height;
    for (const id of ['lower', 'west']) {
      const [px, py] = screenPoints[id];
      if (Math.hypot(x - px, y - py) > 18) continue;
      document.querySelector(`input[value="${id}"]`).checked = true;
      update();
      break;
    }
  });
  play.addEventListener('click', () => {
    if (timer) return stop();
    if (minute.value === minute.max) minute.value = '0';
    update();
    play.textContent = 'Pause';
    timer = setInterval(() => {
      minute.stepUp();
      update();
      if (minute.value === minute.max) stop();
    }, 160);
  });
} catch (error) {
  get('error').hidden = false;
  get('error').textContent = `${error.message}. Generate the shift trace using the README commands.`;
}
