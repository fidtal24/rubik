// The browser app: Python (the rubik package, via Pyodide) owns the cube and the move queue;
// this file draws it with three.js and handles input. Python is called through rubik.web.bridge,
// which takes and returns JSON text.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const COLOR_LETTERS = "ORWYBG";
const COLOR_NAMES = ["orange", "red", "white", "yellow", "blue", "green"];
const STICKER_COLORS = ["#ff6a13", "#c8102e", "#f4f4ef", "#ffd200", "#0a47b8", "#00a356"];
const FACE_LETTERS = "FBUDLR";
const FACE_KEYS = { KeyF: "F", KeyB: "B", KeyU: "U", KeyD: "D", KeyL: "L", KeyR: "R" };
const STORAGE_KEY = "rubik.myPatterns";
const PANEL_WIDTH = 300;

const $ = (id) => document.getElementById(id);

// ---------------------------------------------------------------- Python

let game = null;
let checkText = null;

function call(method, ...args) {
	return JSON.parse(game[method](...args));
}

async function startPython() {
	setLoading("Loading Python…");
	const pyodide = await loadPyodide({ indexURL: PYODIDE_URL });
	setLoading("Loading numpy…");
	await pyodide.loadPackage("numpy");
	setLoading("Loading the cube…");
	const response = await fetch("rubik.zip");
	if (!response.ok) throw new Error(`rubik.zip: ${response.status} (run scripts/build_web.py)`);
	pyodide.unpackArchive(await response.arrayBuffer(), "zip", { extractDir: "/home/pyodide/lib" });
	pyodide.runPython(`
import sys
sys.path.insert(0, "/home/pyodide/lib")
from rubik.web.bridge import WebGame, check_text
game = WebGame(3, "checkerboard")
`);
	game = pyodide.globals.get("game");
	checkText = pyodide.globals.get("check_text");
}

function setLoading(text, isError = false) {
	$("loading-text").textContent = text;
	$("loading").classList.toggle("error", isError);
}

// ---------------------------------------------------------------- scene

const stage = $("stage");
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
stage.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 400);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.enablePan = false;

scene.add(new THREE.HemisphereLight(0xffffff, 0x30364a, 1.3));
const keyLight = new THREE.DirectionalLight(0xffffff, 2.4);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(2048, 2048);
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0xc8d8ff, 0.7);
scene.add(fillLight);
const rimLight = new THREE.DirectionalLight(0xffffff, 0.5);
scene.add(rimLight);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.3 }));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const stickerMaterials = STICKER_COLORS.map(
	(color) => new THREE.MeshStandardMaterial({ color, roughness: 0.28, metalness: 0.0 }));
const bodyMaterial = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: 0.5, metalness: 0.05 });
const bodyGeometry = new RoundedBoxGeometry(0.97, 0.97, 0.97, 4, 0.11);
const stickerGeometry = roundedSquare(0.82, 0.13);

const cubeGroup = new THREE.Group();
scene.add(cubeGroup);
let cubies = [];        // { object, base }
let stickerMeshes = []; // meshes with userData.index into the sticker list
let size = 3;

function roundedSquare(side, radius) {
	const h = side / 2;
	const shape = new THREE.Shape();
	shape.moveTo(-h + radius, -h);
	shape.lineTo(h - radius, -h);
	shape.quadraticCurveTo(h, -h, h, -h + radius);
	shape.lineTo(h, h - radius);
	shape.quadraticCurveTo(h, h, h - radius, h);
	shape.lineTo(-h + radius, h);
	shape.quadraticCurveTo(-h, h, -h, h - radius);
	shape.lineTo(-h, -h + radius);
	shape.quadraticCurveTo(-h, -h, -h + radius, -h);
	return new THREE.ShapeGeometry(shape, 8);
}

function buildCube(layout) {
	cubeGroup.clear();
	cubies = [];
	stickerMeshes = [];
	size = layout.size;
	const outward = new THREE.Vector3(0, 0, 1);
	for (const cubie of layout.cubies) {
		const object = new THREE.Group();
		const body = new THREE.Mesh(bodyGeometry, bodyMaterial);
		body.castShadow = true;
		body.receiveShadow = true;
		object.add(body);
		cubie.stickers.forEach((index, face) => {
			if (index < 0) return;
			const normal = new THREE.Vector3(...layout.faceAxes[face]);
			const sticker = new THREE.Mesh(stickerGeometry, stickerMaterials[0]);
			sticker.position.copy(normal).multiplyScalar(0.487);
			sticker.quaternion.setFromUnitVectors(outward, normal);
			sticker.userData.index = index;
			object.add(sticker);
			stickerMeshes.push(sticker);
		});
		const base = new THREE.Vector3(...cubie.position);
		object.position.copy(base);
		cubeGroup.add(object);
		cubies.push({ object, base });
	}
	frameScene();
}

function frameScene() {
	const radius = size * 0.9;
	ground.position.y = -size / 2 - 0.45;
	keyLight.position.set(size * 1.6, size * 3.2, size * 2.2);
	const s = keyLight.shadow.camera;
	s.left = s.bottom = -size * 1.6;
	s.right = s.top = size * 1.6;
	s.near = 0.1;
	s.far = size * 10;
	s.updateProjectionMatrix();
	fillLight.position.set(-size * 3, size, size);
	rimLight.position.set(-size, size * 2, -size * 3);
	controls.minDistance = radius * 2;
	controls.maxDistance = radius * 8;
	resetView();
}

function resetView() {
	const distance = (size * 0.9) / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) * 1.25;
	camera.position.copy(new THREE.Vector3(1, 0.8, 1.45).normalize().multiplyScalar(distance));
	controls.target.set(0, 0, 0);
	controls.update();
}

function resize() {
	const width = window.innerWidth;
	const height = window.innerHeight;
	renderer.setSize(width, height);
	camera.aspect = width / height;
	// keep the cube centered in the space left of the panel on wide screens
	const shift = width > 700 ? (PANEL_WIDTH + 16) / 2 : 0;
	camera.setViewOffset(width, height, shift, 0, width, height);
	camera.updateProjectionMatrix();
}
window.addEventListener("resize", resize);
resize();

function paint(stickers) {
	for (const mesh of stickerMeshes) mesh.material = stickerMaterials[stickers[mesh.userData.index]];
}

function ease(t) {
	return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

// ---------------------------------------------------------------- frames

let currentStickers = [];
let lastStickerKey = "";
const shown = {};
const turnQuaternion = new THREE.Quaternion();
const turnAxis = new THREE.Vector3();

function applyFrame(frame) {
	const key = frame.stickers.join("");
	if (key !== lastStickerKey) {
		lastStickerKey = key;
		currentStickers = frame.stickers;
		if (!editing) paint(currentStickers);
	}
	const turning = frame.turning;
	const moving = new Set(turning ? turning.cubies : []);
	if (turning) {
		turnAxis.set(...turning.axis);
		turnQuaternion.setFromAxisAngle(turnAxis, THREE.MathUtils.degToRad(turning.degrees * ease(turning.progress)));
	}
	cubies.forEach(({ object, base }, i) => {
		if (turning && moving.has(i)) {
			object.position.copy(base).applyQuaternion(turnQuaternion);
			object.quaternion.copy(turnQuaternion);
		} else {
			object.position.copy(base);
			object.quaternion.identity();
		}
	});
	show("moves-count", frame.history);
	show("queued", frame.queued);
	if (shown.solved !== frame.solved) {
		shown.solved = frame.solved;
		$("badge").classList.toggle("off", !frame.solved);
	}
	if (shown.busy !== frame.busy) {
		shown.busy = frame.busy;
		$("edit").disabled = frame.busy;
	}
}

function show(id, value) {
	if (shown[id] !== value) {
		shown[id] = value;
		$(id).textContent = value;
	}
}

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
	const dt = Math.min(clock.getDelta(), 0.1);
	if (game && !editing) applyFrame(call("frame", dt));
	controls.update();
	renderer.render(scene, camera);
});

// ---------------------------------------------------------------- panel

let toastTimer = null;
function toast(message, kind = "") {
	const element = $("toast");
	element.textContent = message;
	element.className = `show ${kind}`;
	clearTimeout(toastTimer);
	toastTimer = setTimeout(() => { element.className = ""; }, 3500);
}

function report(result, success) {
	if (!result.ok) toast(result.error, "bad");
	else if (success) toast(success, "good");
	return result.ok;
}

function myPatterns() {
	try {
		return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
	} catch {
		return [];
	}
}

function refreshInfo() {
	const info = call("info");
	$("size").value = info.size;
	const select = $("pattern");
	select.replaceChildren();
	select.append(new Option(info.pattern ? "" : "Your cube", "", true, !info.pattern));
	select.options[0].disabled = true;
	select.options[0].hidden = Boolean(info.pattern);
	const builtIn = document.createElement("optgroup");
	builtIn.label = "Patterns";
	for (const pattern of info.patterns) {
		builtIn.append(new Option(pattern.name, `p:${pattern.name}`, false, pattern.name === info.pattern));
	}
	select.append(builtIn);
	const mine = myPatterns();
	if (mine.length) {
		const group = document.createElement("optgroup");
		group.label = "My patterns";
		mine.forEach((pattern, i) => {
			const n = Math.round(Math.sqrt(pattern.text.split(/\s+/)[0].length));
			group.append(new Option(`${pattern.name} (${n}×${n})`, `m:${i}`));
		});
		select.append(group);
	}
	const description = info.patterns.find((p) => p.name === info.pattern)?.description;
	$("pattern-description").textContent = description ? `${description}.` : "";
	$("cube-text").value = info.text;
	const canSolve = info.solvers.length > 0;
	$("solve").disabled = !canSolve;
	$("solve").title = canSolve ? "S" : `No solver for ${info.size}×${info.size} yet`;
}

function rebuild() {
	buildCube(call("layout"));
	lastStickerKey = "";
	applyFrame(call("frame", 0));
	refreshInfo();
}

function setupPanel(info) {
	for (let n = info.minSize; n <= info.maxSize; n++) $("size").append(new Option(`${n}×${n}×${n}`, n));
	$("size").addEventListener("change", (e) => {
		if (report(call("set_size", Number(e.target.value)))) rebuild();
	});
	$("pattern").addEventListener("change", (e) => {
		const [kind, value] = e.target.value.split(/:(.*)/s);
		const result = kind === "p" ? call("set_pattern", value) : call("load_text", myPatterns()[Number(value)].text);
		if (report(result)) rebuild();
	});
	$("scramble").addEventListener("click", () => report(call("scramble", 0)));
	$("solve").addEventListener("click", solve);
	$("undo").addEventListener("click", () => call("undo"));
	$("reset-view").addEventListener("click", resetView);
	$("moves-form").addEventListener("submit", (e) => {
		e.preventDefault();
		if (playMoves($("moves").value)) $("moves").value = "";
	});
	$("speed").addEventListener("input", (e) => call("set_speed", 1 / Number(e.target.value)));
	call("set_speed", 1 / Number($("speed").value));  // the browser may restore the slider on reload
	$("text-load").addEventListener("click", () => {
		if (report(call("load_text", $("cube-text").value.trim()), "Loaded.")) rebuild();
	});
	$("text-copy").addEventListener("click", async () => {
		await navigator.clipboard.writeText($("cube-text").value);
		toast("Copied.", "good");
	});
	setupEditor();
}

function playMoves(text) {
	if (editing || !text.trim()) return false;
	return report(call("push", text.trim()));
}

function solve() {
	const result = call("solve");
	if (report(result) && result.moves === 0) toast("Already solved.", "good");
}

function changeSpeed(factor) {
	const slider = $("speed");
	const value = Math.min(Number(slider.max), Math.max(Number(slider.min), Number(slider.value) * factor));
	slider.value = value;
	call("set_speed", 1 / value);
}

// ---------------------------------------------------------------- editor

let editing = false;
let editStickers = null;
let paintColor = 0;

function setupEditor() {
	COLOR_NAMES.forEach((name, color) => {
		const swatch = document.createElement("button");
		swatch.style.background = STICKER_COLORS[color];
		swatch.setAttribute("role", "radio");
		swatch.setAttribute("aria-label", name);
		swatch.setAttribute("aria-checked", String(color === paintColor));
		swatch.addEventListener("click", () => {
			paintColor = color;
			for (const other of $("palette").children) other.setAttribute("aria-checked", String(other === swatch));
		});
		$("palette").append(swatch);
	});
	$("edit").addEventListener("click", () => (editing ? stopEditing() : startEditing()));
	$("edit-cancel").addEventListener("click", stopEditing);
	$("edit-check").addEventListener("click", () => report(JSON.parse(checkText(editedText())), "This cube is possible."));
	$("edit-use").addEventListener("click", () => {
		if (report(call("load_text", editedText()), "Loaded your cube.")) {
			stopEditing();
			rebuild();
		}
	});
	$("edit-save").addEventListener("click", () => {
		const name = $("save-name").value.trim();
		if (!name) return toast("Give it a name first.", "bad");
		const text = editedText();
		if (!report(JSON.parse(checkText(text)))) return;
		const mine = myPatterns().filter((p) => p.name !== name);
		mine.push({ name, text });
		localStorage.setItem(STORAGE_KEY, JSON.stringify(mine));
		toast(`Saved "${name}".`, "good");
		refreshInfo();
	});

	// a click (not a drag) on a sticker paints it
	const raycaster = new THREE.Raycaster();
	const pointer = new THREE.Vector2();
	let down = null;
	renderer.domElement.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
	renderer.domElement.addEventListener("pointerup", (e) => {
		if (!editing || !down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
		const rect = renderer.domElement.getBoundingClientRect();
		pointer.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
		raycaster.setFromCamera(pointer, camera);
		const hit = raycaster.intersectObjects(stickerMeshes, false)[0];
		if (!hit) return;
		editStickers[hit.object.userData.index] = paintColor;
		paint(editStickers);
	});
}

function editedText() {
	const perFace = size * size;
	return [0, 1, 2, 3, 4, 5]
		.map((f) => editStickers.slice(f * perFace, (f + 1) * perFace).map((c) => COLOR_LETTERS[c]).join(""))
		.join(" ");
}

function startEditing() {
	editing = true;
	editStickers = currentStickers.slice();
	for (const { object, base } of cubies) {
		object.position.copy(base);
		object.quaternion.identity();
	}
	$("editor").hidden = false;
	$("edit").classList.add("active");
	$("edit").textContent = "Stop painting";
	stage.classList.add("painting");
	for (const id of ["scramble", "solve", "undo", "size", "pattern"]) $(id).disabled = true;
}

function stopEditing() {
	editing = false;
	editStickers = null;
	paint(currentStickers);
	$("editor").hidden = true;
	$("edit").classList.remove("active");
	$("edit").textContent = "Paint stickers";
	stage.classList.remove("painting");
	for (const id of ["scramble", "undo", "size", "pattern"]) $(id).disabled = false;
	refreshInfo();
}

// ---------------------------------------------------------------- keyboard

let pendingLayer = null;

window.addEventListener("keydown", (e) => {
	if (!game || editing || e.metaKey || e.ctrlKey) return;
	if (e.target.closest && e.target.closest("input, textarea, select")) return;
	const code = e.code;
	if (/^Digit[1-9]$/.test(code)) {
		pendingLayer = Number(code.slice(5));
		return;
	}
	const layer = pendingLayer;
	pendingLayer = null;

	let move = null;
	if (code in FACE_KEYS) {
		const letter = FACE_KEYS[code];
		const prime = e.shiftKey ? "'" : "";
		if (e.altKey) {
			const width = layer || 2;
			move = width === 1 ? letter + prime : `${width === 2 ? "" : width}${letter}w${prime}`;
		} else {
			move = `${layer && layer > 1 ? layer : ""}${letter}${prime}`;
		}
	} else if (code === "ArrowLeft") move = e.shiftKey ? "F'_" : "U_";
	else if (code === "ArrowRight") move = e.shiftKey ? "F_" : "U'_";
	else if (code === "ArrowUp") move = "R_";
	else if (code === "ArrowDown") move = "R'_";
	else if (code === "KeyZ" || code === "Backspace") call("undo");
	else if (code === "KeyM") call("scramble", 0);
	else if (code === "KeyS") solve();
	else if (code === "Equal" || code === "NumpadAdd") changeSpeed(1.5);
	else if (code === "Minus" || code === "NumpadSubtract") changeSpeed(1 / 1.5);
	else return;
	e.preventDefault();
	if (move) playMoves(move);
});

// ---------------------------------------------------------------- start

startPython()
	.then(() => {
		const info = call("info");
		setupPanel(info);
		rebuild();
		$("loading").hidden = true;
		$("panel").hidden = false;
	})
	.catch((error) => {
		console.error(error);
		setLoading(`Could not start: ${error.message}`, true);
	});
