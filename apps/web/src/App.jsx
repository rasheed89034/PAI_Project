// // // import { useState } from 'react'
// // // import heroImg from './assets/hero.png'
// // // import reactLogo from './assets/react.svg'
// // // import viteLogo from './assets/vite.svg'
// // // import './App.css'

// // // function App() {
// // //   const [count, setCount] = useState(0)

// // //   return (
// // //     <>
// // //       <section id="center">
// // //         <div className="hero">
// // //           <img src={heroImg} className="base" width="170" height="179" alt="" />
// // //           <img src={reactLogo} className="framework" alt="React logo" />
// // //           <img src={viteLogo} className="vite" alt="Vite logo" />
// // //         </div>
// // //         <div>
// // //           <h1>Get started</h1>
// // //           <p>
// // //             Edit <code>src/App.jsx</code> and save to test <code>HMR</code>
// // //           </p>
// // //         </div>
// // //         <button
// // //           type="button"
// // //           className="counter"
// // //           onClick={() => setCount((count) => count + 1)}
// // //         >
// // //           Count is {count}
// // //         </button>
// // //       </section>

// // //       <div className="ticks"></div>

// // //       <section id="next-steps">
// // //         <div id="docs">
// // //           <svg className="icon" role="presentation" aria-hidden="true">
// // //             <use href="/icons.svg#documentation-icon"></use>
// // //           </svg>
// // //           <h2>Documentation</h2>
// // //           <p>Your questions, answered</p>
// // //           <ul>
// // //             <li>
// // //               <a href="https://vite.dev/" target="_blank">
// // //                 <img className="logo" src={viteLogo} alt="" />
// // //                 Explore Vite
// // //               </a>
// // //             </li>
// // //             <li>
// // //               <a href="https://react.dev/" target="_blank">
// // //                 <img className="button-icon" src={reactLogo} alt="" />
// // //                 Learn more
// // //               </a>
// // //             </li>
// // //           </ul>
// // //         </div>
// // //         <div id="social">
// // //           <svg className="icon" role="presentation" aria-hidden="true">
// // //             <use href="/icons.svg#social-icon"></use>
// // //           </svg>
// // //           <h2>Connect with us</h2>
// // //           <p>Join the Vite community</p>
// // //           <ul>
// // //             <li>
// // //               <a href="https://github.com/vitejs/vite" target="_blank">
// // //                 <svg
// // //                   className="button-icon"
// // //                   role="presentation"
// // //                   aria-hidden="true"
// // //                 >
// // //                   <use href="/icons.svg#github-icon"></use>
// // //                 </svg>
// // //                 GitHub
// // //               </a>
// // //             </li>
// // //             <li>
// // //               <a href="https://chat.vite.dev/" target="_blank">
// // //                 <svg
// // //                   className="button-icon"
// // //                   role="presentation"
// // //                   aria-hidden="true"
// // //                 >
// // //                   <use href="/icons.svg#discord-icon"></use>
// // //                 </svg>
// // //                 Discord
// // //               </a>
// // //             </li>
// // //             <li>
// // //               <a href="https://x.com/vite_js" target="_blank">
// // //                 <svg
// // //                   className="button-icon"
// // //                   role="presentation"
// // //                   aria-hidden="true"
// // //                 >
// // //                   <use href="/icons.svg#x-icon"></use>
// // //                 </svg>
// // //                 X.com
// // //               </a>
// // //             </li>
// // //             <li>
// // //               <a href="https://bsky.app/profile/vite.dev" target="_blank">
// // //                 <svg
// // //                   className="button-icon"
// // //                   role="presentation"
// // //                   aria-hidden="true"
// // //                 >
// // //                   <use href="/icons.svg#bluesky-icon"></use>
// // //                 </svg>
// // //                 Bluesky
// // //               </a>
// // //             </li>
// // //           </ul>
// // //         </div>
// // //       </section>

// // //       <div className="ticks"></div>
// // //       <section id="spacer"></section>
// // //     </>
// // //   )
// // // }

// // // export default App

// // import { useEffect, useRef, useState } from "react";
// // import { FilesetResolver, HandLandmarker } from "@mediapipe/tasks-vision";
// // import "./App.css";

// // const WS_URL = "ws://localhost:8000/ws/predict";
// // const MODES = ["auto", "letters", "numbers", "words"];

// // const HAND_CONNECTIONS = [
// //   [0, 1], [1, 2], [2, 3], [3, 4],
// //   [0, 5], [5, 6], [6, 7], [7, 8],
// //   [5, 9], [9, 10], [10, 11], [11, 12],
// //   [9, 13], [13, 14], [14, 15], [15, 16],
// //   [13, 17], [17, 18], [18, 19], [19, 20],
// //   [0, 17],
// // ];

// // function speakText(text) {
// //   if (!text || !("speechSynthesis" in window)) return;
// //   window.speechSynthesis.cancel();
// //   const utter = new SpeechSynthesisUtterance(text);
// //   utter.rate = 1.0;
// //   window.speechSynthesis.speak(utter);
// // }

// // export default function App() {
// //   const videoRef = useRef(null);
// //   const canvasRef = useRef(null);
// //   const wsRef = useRef(null);
// //   const landmarkerRef = useRef(null);
// //   const rafRef = useRef(null);
// //   const lastSentRef = useRef(0);

// //   const [wsStatus, setWsStatus] = useState("connecting");
// //   const [camReady, setCamReady] = useState(false);
// //   const [modelReady, setModelReady] = useState(false);
// //   const [mirror, setMirror] = useState(true);
// //   const [autoSpeak, setAutoSpeak] = useState(false);

// //   const [mode, setMode] = useState("auto");
// //   const [threshold, setThreshold] = useState(0.75);
// //   const [holdTime, setHoldTime] = useState(0.8);
// //   const [cooldown, setCooldown] = useState(1.0);

// //   const [pred, setPred] = useState({
// //     state: "IDLE",
// //     label: null,
// //     type: null,
// //     confidence: 0,
// //     hold_progress: 0,
// //     committed_text: "",
// //     current_buffer: "",
// //     full_text: "",
// //   });

// //   const predRef = useRef(pred);
// //   predRef.current = pred;
// //   const mirrorRef = useRef(mirror);
// //   mirrorRef.current = mirror;
// //   const autoSpeakRef = useRef(autoSpeak);
// //   autoSpeakRef.current = autoSpeak;

// //   // 1. Connect WebSocket to FastAPI
// //   useEffect(() => {
// //     const ws = new WebSocket(WS_URL);
// //     wsRef.current = ws;

// //     ws.onopen = () => setWsStatus("connected");
// //     ws.onclose = () => setWsStatus("disconnected");
// //     ws.onerror = () => setWsStatus("error");
// //     ws.onmessage = (e) => {
// //       const data = JSON.parse(e.data);
// //       setPred(data);
// //       if (autoSpeakRef.current && data.finalized_word) {
// //         speakText(data.finalized_word);
// //       }
// //     };

// //     return () => ws.close();
// //   }, []);

// //   // 2. Push config updates to FastAPI
// //   useEffect(() => {
// //     const ws = wsRef.current;
// //     if (ws && ws.readyState === WebSocket.OPEN) {
// //       ws.send(
// //         JSON.stringify({
// //           type: "config",
// //           mode,
// //           alpha_threshold: threshold,
// //           word_threshold: Math.max(0.5, threshold - 0.05),
// //           hold_time: holdTime,
// //           cooldown_time: cooldown,
// //         })
// //       );
// //     }
// //   }, [mode, threshold, holdTime, cooldown, wsStatus]);

// //   // 3. Load MediaPipe HandLandmarker + start webcam
// //   useEffect(() => {
// //     let stream = null;
// //     let cancelled = false;

// //     async function init() {
// //       const vision = await FilesetResolver.forVisionTasks(
// //         "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
// //       );
// //       const landmarker = await HandLandmarker.createFromOptions(vision, {
// //         baseOptions: { modelAssetPath: "/hand_landmarker.task" },
// //         runningMode: "VIDEO",
// //         numHands: 2,
// //         minHandDetectionConfidence: 0.5,
// //         minTrackingConfidence: 0.5,
// //       });
// //       if (cancelled) {
// //         landmarker.close();
// //         return;
// //       }
// //       landmarkerRef.current = landmarker;
// //       setModelReady(true);

// //       stream = await navigator.mediaDevices.getUserMedia({
// //         video: { width: 640, height: 480, facingMode: "user" },
// //         audio: false,
// //       });
// //       if (cancelled) {
// //         stream.getTracks().forEach((t) => t.stop());
// //         return;
// //       }
// //       const video = videoRef.current;
// //       video.srcObject = stream;
// //       await video.play();
// //       setCamReady(true);

// //       const loop = () => {
// //         if (cancelled) return;
// //         const v = videoRef.current;
// //         const c = canvasRef.current;
// //         const lm = landmarkerRef.current;

// //         if (v && c && lm && v.readyState >= 2) {
// //           const w = v.videoWidth || 640;
// //           const h = v.videoHeight || 480;
// //           if (c.width !== w || c.height !== h) {
// //             c.width = w;
// //             c.height = h;
// //           }

// //           const nowMs = performance.now();
// //           const res = lm.detectForVideo(v, nowMs);
// //           drawOverlay(c.getContext("2d"), w, h, res.landmarks || [], predRef.current, mirrorRef.current);

// //           // Send landmarks to FastAPI (~20 fps)
// //           if (
// //             wsRef.current &&
// //             wsRef.current.readyState === WebSocket.OPEN &&
// //             nowMs - lastSentRef.current >= 50
// //           ) {
// //             lastSentRef.current = nowMs;
// //             const landmarks = (res.landmarks || []).map((hand) =>
// //               hand.map((p) => [p.x, p.y, p.z])
// //             );
// //             const handedness = (res.handednesses || []).map(
// //               (hd) => hd?.[0]?.categoryName || "Right"
// //             );
// //             wsRef.current.send(
// //               JSON.stringify({
// //                 type: "frame",
// //                 timestamp: nowMs / 1000,
// //                 width: w,
// //                 height: h,
// //                 landmarks,
// //                 handedness,
// //               })
// //             );
// //           }
// //         }
// //         rafRef.current = requestAnimationFrame(loop);
// //       };
// //       rafRef.current = requestAnimationFrame(loop);
// //     }

// //     init().catch((err) => console.error("Init error:", err));

// //     return () => {
// //       cancelled = true;
// //       if (rafRef.current) cancelAnimationFrame(rafRef.current);
// //       if (landmarkerRef.current) landmarkerRef.current.close();
// //       if (stream) stream.getTracks().forEach((t) => t.stop());
// //     };
// //   }, []);

// //   function sendControl(action) {
// //     if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
// //       wsRef.current.send(JSON.stringify({ type: "control", action }));
// //     }
// //   }

// //   return (
// //     <div className="app">
// //       <div className="header">
// //         <h1>ASL Real-Time Translator</h1>
// //         <div className="status-row">
// //           <span className={`badge ${wsStatus === "connected" ? "ok" : "err"}`}>
// //             API: {wsStatus}
// //           </span>
// //           <span className={`badge ${modelReady ? "ok" : ""}`}>
// //             MediaPipe: {modelReady ? "ready" : "loading..."}
// //           </span>
// //           <span className={`badge ${camReady ? "ok" : ""}`}>
// //             Camera: {camReady ? "on" : "starting..."}
// //           </span>
// //         </div>
// //       </div>

// //       <div className="layout">
// //         {/* Left: Live Webcam + Hand Skeleton Overlay */}
// //         <div className="card">
// //           <div className="video-wrap">
// //             <video ref={videoRef} playsInline muted className={mirror ? "mirrored" : ""} />
// //             <canvas ref={canvasRef} />
// //           </div>

// //           <div className="mode-bar">
// //             {MODES.map((m) => (
// //               <button
// //                 key={m}
// //                 className={mode === m ? "active" : ""}
// //                 onClick={() => setMode(m)}
// //               >
// //                 {m.toUpperCase()}
// //               </button>
// //             ))}
// //             <button onClick={() => setMirror((v) => !v)}>
// //               Mirror: {mirror ? "ON" : "OFF"}
// //             </button>
// //           </div>
// //         </div>

// //         {/* Right: Prediction, Formed Text, Controls, Settings */}
// //         <div className="panel-stack">
// //           <div className="card">
// //             <div className="pred-box">
// //               <div>
// //                 <div className="pred-label">
// //                   {pred.label ? pred.label.toUpperCase() : "—"}
// //                 </div>
// //                 <div className="pred-meta">
// //                   State: <strong>{pred.state}</strong> | Type:{" "}
// //                   <strong>{pred.type || "none"}</strong> | Conf:{" "}
// //                   <strong>{(pred.confidence * 100).toFixed(0)}%</strong>
// //                 </div>
// //               </div>
// //             </div>
// //             <div className="progress-bar">
// //               <div
// //                 className="progress-fill"
// //                 style={{ width: `${Math.round(pred.hold_progress * 100)}%` }}
// //               />
// //             </div>
// //           </div>

// //           <div className="card">
// //             <div style={{ fontSize: "0.85rem", color: "#94a3b8", marginBottom: 8 }}>
// //               FORMED TEXT
// //             </div>
// //             <div className="transcript">
// //               {pred.committed_text && <span>{pred.committed_text} </span>}
// //               {pred.current_buffer && (
// //                 <span className="buffer">{pred.current_buffer}</span>
// //               )}
// //               {!pred.full_text && (
// //                 <span style={{ color: "#475569", fontWeight: 400 }}>
// //                   Show a sign and hold to confirm...
// //                 </span>
// //               )}
// //             </div>

// //             <div className="controls">
// //               <button className="primary" onClick={() => speakText(pred.full_text)}>
// //                 Speak
// //               </button>
// //               <button onClick={() => sendControl("space")}>Space</button>
// //               <button onClick={() => sendControl("backspace")}>Backspace</button>
// //               <button className="danger" onClick={() => sendControl("clear")}>
// //                 Clear
// //               </button>
// //               <button
// //                 className={autoSpeak ? "active" : ""}
// //                 onClick={() => setAutoSpeak((v) => !v)}
// //               >
// //                 Auto-Speak: {autoSpeak ? "ON" : "OFF"}
// //               </button>
// //             </div>
// //           </div>

// //           <div className="card">
// //             <div style={{ fontSize: "0.85rem", color: "#94a3b8" }}>SETTINGS</div>
// //             <div className="settings-grid">
// //               <label className="setting-row">
// //                 <span>Confidence: {(threshold * 100).toFixed(0)}%</span>
// //                 <input
// //                   type="range"
// //                   min="0.4"
// //                   max="0.95"
// //                   step="0.05"
// //                   value={threshold}
// //                   onChange={(e) => setThreshold(parseFloat(e.target.value))}
// //                 />
// //               </label>
// //               <label className="setting-row">
// //                 <span>Hold Time: {holdTime.toFixed(1)}s</span>
// //                 <input
// //                   type="range"
// //                   min="0.3"
// //                   max="2.0"
// //                   step="0.1"
// //                   value={holdTime}
// //                   onChange={(e) => setHoldTime(parseFloat(e.target.value))}
// //                 />
// //               </label>
// //               <label className="setting-row">
// //                 <span>Cooldown: {cooldown.toFixed(1)}s</span>
// //                 <input
// //                   type="range"
// //                   min="0.3"
// //                   max="2.0"
// //                   step="0.1"
// //                   value={cooldown}
// //                   onChange={(e) => setCooldown(parseFloat(e.target.value))}
// //                 />
// //               </label>
// //             </div>
// //           </div>
// //         </div>
// //       </div>
// //     </div>
// //   );
// // }

// // function drawOverlay(ctx, w, h, hands, pred, mirror) {
// //   ctx.clearRect(0, 0, w, h);

// //   for (const hand of hands) {
// //     const px = (p) => (mirror ? (1 - p.x) * w : p.x * w);
// //     const py = (p) => p.y * h;

// //     // Green bones
// //     ctx.strokeStyle = "#22c55e";
// //     ctx.lineWidth = 3;
// //     for (const [a, b] of HAND_CONNECTIONS) {
// //       ctx.beginPath();
// //       ctx.moveTo(px(hand[a]), py(hand[a]));
// //       ctx.lineTo(px(hand[b]), py(hand[b]));
// //       ctx.stroke();
// //     }

// //     // Red joints
// //     ctx.fillStyle = "#ef4444";
// //     for (const p of hand) {
// //       ctx.beginPath();
// //       ctx.arc(px(p), py(p), 4.5, 0, Math.PI * 2);
// //       ctx.fill();
// //     }
// //   }

// //   // Hold-to-Confirm progress ring (top-right corner)
// //   if (pred.hold_progress > 0) {
// //     const cx = w - 42;
// //     const cy = 42;
// //     const r = 22;
// //     ctx.beginPath();
// //     ctx.arc(cx, cy, r, 0, Math.PI * 2);
// //     ctx.strokeStyle = "rgba(255,255,255,0.2)";
// //     ctx.lineWidth = 6;
// //     ctx.stroke();

// //     ctx.beginPath();
// //     ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * pred.hold_progress);
// //     ctx.strokeStyle = "#22c55e";
// //     ctx.lineWidth = 6;
// //     ctx.stroke();
// //   }
// // }



// import { useEffect, useRef, useState } from "react";
// import { FilesetResolver, HandLandmarker } from "@mediapipe/tasks-vision";
// import "./App.css";

// const WS_URL = "ws://localhost:8000/ws/predict";
// const MODES = ["auto", "letters", "numbers", "words"];
// const TRAINED_WORDS = [
//   "I", "apple", "can", "get", "good", "have", "help", "how", "like",
//   "love", "my", "no", "sorry", "thank-you", "want", "yes", "you", "your",
// ];

// const HAND_CONNECTIONS = [
//   [0, 1], [1, 2], [2, 3], [3, 4],
//   [0, 5], [5, 6], [6, 7], [7, 8],
//   [5, 9], [9, 10], [10, 11], [11, 12],
//   [9, 13], [13, 14], [14, 15], [15, 16],
//   [13, 17], [17, 18], [18, 19], [19, 20],
//   [0, 17],
// ];

// function speakText(text, rate = 1.0) {
//   if (!text || !("speechSynthesis" in window)) return;
//   window.speechSynthesis.cancel();
//   const utter = new SpeechSynthesisUtterance(text);
//   utter.rate = rate;
//   window.speechSynthesis.speak(utter);
// }

// export default function App() {
//   const videoRef = useRef(null);
//   const canvasRef = useRef(null);
//   const wsRef = useRef(null);
//   const landmarkerRef = useRef(null);
//   const rafRef = useRef(null);
//   const lastSentRef = useRef(0);

//   const [wsStatus, setWsStatus] = useState("connecting");
//   const [camReady, setCamReady] = useState(false);
//   const [modelReady, setModelReady] = useState(false);
//   const [handsCount, setHandsCount] = useState(0);
//   const [mirror, setMirror] = useState(true);
//   const [paused, setPaused] = useState(false);
//   const [autoSpeak, setAutoSpeak] = useState(false);
//   const [copied, setCopied] = useState(false);
//   const [showGuide, setShowGuide] = useState(false);

//   const [mode, setMode] = useState("auto");
//   const [threshold, setThreshold] = useState(0.75);
//   const [holdTime, setHoldTime] = useState(0.8);
//   const [cooldown, setCooldown] = useState(1.0);
//   const [speechRate, setSpeechRate] = useState(1.0);

//   const [pred, setPred] = useState({
//     state: "IDLE",
//     label: null,
//     type: null,
//     confidence: 0,
//     hold_progress: 0,
//     committed_text: "",
//     current_buffer: "",
//     full_text: "",
//   });

//   const predRef = useRef(pred);
//   predRef.current = pred;
//   const mirrorRef = useRef(mirror);
//   mirrorRef.current = mirror;
//   const pausedRef = useRef(paused);
//   pausedRef.current = paused;
//   const autoSpeakRef = useRef(autoSpeak);
//   autoSpeakRef.current = autoSpeak;
//   const speechRateRef = useRef(speechRate);
//   speechRateRef.current = speechRate;

//   // 1. Auto-reconnecting WebSocket
//   useEffect(() => {
//     let closedByUser = false;
//     let retryTimer = null;

//     function connect() {
//       setWsStatus("connecting");
//       const ws = new WebSocket(WS_URL);
//       wsRef.current = ws;

//       ws.onopen = () => setWsStatus("connected");
//       ws.onmessage = (e) => {
//         const data = JSON.parse(e.data);
//         setPred(data);
//         if (autoSpeakRef.current && data.finalized_word) {
//           speakText(data.finalized_word, speechRateRef.current);
//         }
//       };
//       ws.onerror = () => ws.close();
//       ws.onclose = () => {
//         setWsStatus("disconnected");
//         if (!closedByUser) {
//           retryTimer = setTimeout(connect, 2000);
//         }
//       };
//     }

//     connect();
//     return () => {
//       closedByUser = true;
//       if (retryTimer) clearTimeout(retryTimer);
//       if (wsRef.current) wsRef.current.close();
//     };
//   }, []);

//   // 2. Sync settings to FastAPI
//   useEffect(() => {
//     const ws = wsRef.current;
//     if (ws && ws.readyState === WebSocket.OPEN) {
//       ws.send(
//         JSON.stringify({
//           type: "config",
//           mode,
//           alpha_threshold: threshold,
//           word_threshold: Math.max(0.5, threshold - 0.05),
//           hold_time: holdTime,
//           cooldown_time: cooldown,
//         })
//       );
//     }
//   }, [mode, threshold, holdTime, cooldown, wsStatus]);

//   // 3. MediaPipe HandLandmarker + Webcam Loop
//   useEffect(() => {
//     let stream = null;
//     let cancelled = false;

//     async function init() {
//       const vision = await FilesetResolver.forVisionTasks(
//         "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
//       );
//       const landmarker = await HandLandmarker.createFromOptions(vision, {
//         baseOptions: { modelAssetPath: "/hand_landmarker.task" },
//         runningMode: "VIDEO",
//         numHands: 2,
//         minHandDetectionConfidence: 0.5,
//         minTrackingConfidence: 0.5,
//       });
//       if (cancelled) {
//         landmarker.close();
//         return;
//       }
//       landmarkerRef.current = landmarker;
//       setModelReady(true);

//       stream = await navigator.mediaDevices.getUserMedia({
//         video: { width: 640, height: 480, facingMode: "user" },
//         audio: false,
//       });
//       if (cancelled) {
//         stream.getTracks().forEach((t) => t.stop());
//         return;
//       }
//       const video = videoRef.current;
//       video.srcObject = stream;
//       await video.play();
//       setCamReady(true);

//       const loop = () => {
//         if (cancelled) return;
//         const v = videoRef.current;
//         const c = canvasRef.current;
//         const lm = landmarkerRef.current;

//         if (!pausedRef.current && v && c && lm && v.readyState >= 2) {
//           const w = v.videoWidth || 640;
//           const h = v.videoHeight || 480;
//           if (c.width !== w || c.height !== h) {
//             c.width = w;
//             c.height = h;
//           }

//           const nowMs = performance.now();
//           const res = lm.detectForVideo(v, nowMs);
//           const detected = res.landmarks || [];
//           setHandsCount(detected.length);
//           drawOverlay(c.getContext("2d"), w, h, detected, predRef.current, mirrorRef.current);

//           if (
//             wsRef.current &&
//             wsRef.current.readyState === WebSocket.OPEN &&
//             nowMs - lastSentRef.current >= 50
//           ) {
//             lastSentRef.current = nowMs;
//             const landmarks = detected.map((hand) => hand.map((p) => [p.x, p.y, p.z]));
//             const handedness = (res.handednesses || []).map(
//               (hd) => hd?.[0]?.categoryName || "Right"
//             );
//             wsRef.current.send(
//               JSON.stringify({
//                 type: "frame",
//                 timestamp: nowMs / 1000,
//                 width: w,
//                 height: h,
//                 landmarks,
//                 handedness,
//               })
//             );
//           }
//         }
//         rafRef.current = requestAnimationFrame(loop);
//       };
//       rafRef.current = requestAnimationFrame(loop);
//     }

//     init().catch((err) => console.error("Init error:", err));

//     return () => {
//       cancelled = true;
//       if (rafRef.current) cancelAnimationFrame(rafRef.current);
//       if (landmarkerRef.current) landmarkerRef.current.close();
//       if (stream) stream.getTracks().forEach((t) => t.stop());
//     };
//   }, []);

//   function sendControl(action) {
//     if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
//       wsRef.current.send(JSON.stringify({ type: "control", action }));
//     }
//   }

//   function handleCopy() {
//     if (!pred.full_text) return;
//     navigator.clipboard.writeText(pred.full_text);
//     setCopied(true);
//     setTimeout(() => setCopied(false), 1500);
//   }

//   const ringRadius = 29;
//   const ringCircumference = 2 * Math.PI * ringRadius;
//   const ringOffset = ringCircumference * (1 - (pred.hold_progress || 0));

//   return (
//     <div className="app-shell">
//       <div className="app-container">
//         {/* Top Navigation Bar */}
//         <header className="navbar">
//           <div className="brand">
//             <div className="brand-icon" aria-hidden="true">
//               <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
//                 <path d="M18 11V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2" />
//                 <path d="M14 10V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v6" />
//                 <path d="M10 10.5V6a2 2 0 0 0-2-2 2 2 0 0 0-2 2v8" />
//                 <path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15" />
//               </svg>
//             </div>
//             <div>
//               <div className="brand-title">ASL Real-Time Translator</div>
//               <div className="brand-sub">MediaPipe Hand Landmarks + ONNX Neural Classifier</div>
//             </div>
//           </div>

//           <div className="nav-right">
//             <span className={`status-pill ${wsStatus === "connected" ? "ok" : "err"}`}>
//               <span className="dot" />
//               API: {wsStatus}
//             </span>
//             <span className={`status-pill ${modelReady ? "ok" : ""}`}>
//               <span className="dot" />
//               MediaPipe: {modelReady ? "Ready" : "Loading"}
//             </span>
//             <span className={`status-pill ${camReady ? "ok" : ""}`}>
//               <span className="dot" />
//               Camera: {camReady ? "Active" : "Starting"}
//             </span>
//             <button className="btn btn-ghost" onClick={() => setShowGuide(true)}>
//               Supported Signs
//             </button>
//           </div>
//         </header>

//         {/* Main Studio Workspace */}
//         <main className="workspace">
//           {/* Left: Live Camera & Skeleton Overlay */}
//           <section className="glass-card">
//             <div className="camera-stage">
//               <video ref={videoRef} playsInline muted className={mirror ? "mirrored" : ""} />
//               <canvas ref={canvasRef} />

//               <div className="hud-top">
//                 <div className="hud-chip">
//                   <span className="live-dot" style={{ background: paused ? "#f59e0b" : "#22c55e" }} />
//                   {paused ? "PAUSED" : "LIVE"} · {mode.toUpperCase()}
//                 </div>
//                 <div className="hud-chip">
//                   {handsCount} {handsCount === 1 ? "Hand" : "Hands"} Detected
//                 </div>
//               </div>

//               {pred.label && (
//                 <div className="hud-bottom">
//                   <div className="hud-sign-badge">
//                     <strong>{pred.label.toUpperCase()}</strong>
//                     <span>{(pred.confidence * 100).toFixed(0)}%</span>
//                   </div>
//                 </div>
//               )}
//             </div>

//             <div className="camera-toolbar">
//               <div className="segmented" role="tablist" aria-label="Recognition Mode">
//                 {MODES.map((m) => (
//                   <button
//                     key={m}
//                     role="tab"
//                     aria-selected={mode === m}
//                     className={mode === m ? "active" : ""}
//                     onClick={() => setMode(m)}
//                   >
//                     {m.toUpperCase()}
//                   </button>
//                 ))}
//               </div>

//               <div className="tool-actions">
//                 <button
//                   className={`btn ${mirror ? "btn-accent" : ""}`}
//                   onClick={() => setMirror((v) => !v)}
//                 >
//                   Mirror: {mirror ? "ON" : "OFF"}
//                 </button>
//                 <button
//                   className={`btn ${paused ? "btn-danger" : ""}`}
//                   onClick={() => setPaused((v) => !v)}
//                 >
//                   {paused ? "Resume" : "Pause"}
//                 </button>
//               </div>
//             </div>
//           </section>

//           {/* Right: Detection, Formed Text, Settings */}
//           <aside className="side-panel">
//             {/* Live Detection Card */}
//             <div className="glass-card">
//               <div className="card-label">
//                 <span>Live Detection</span>
//                 <span>Hold to Confirm</span>
//               </div>

//               <div className="pred-header">
//                 <div className="pred-main">
//                   <div className={`pred-word ${pred.label ? "" : "empty"}`}>
//                     {pred.label ? pred.label.toUpperCase() : "WAITING"}
//                   </div>
//                   <div className="pred-tags">
//                     <span
//                       className={`tag ${pred.state === "HOLDING"
//                         ? "holding"
//                         : pred.state === "COOLDOWN"
//                           ? "cooldown"
//                           : ""
//                         }`}
//                     >
//                       {pred.state}
//                     </span>
//                     <span className="tag">
//                       Type: {pred.type ? pred.type.toUpperCase() : "NONE"}
//                     </span>
//                   </div>
//                 </div>

//                 <div className="ring-wrap" title="Hold progress">
//                   <svg width="72" height="72" viewBox="0 0 72 72">
//                     <circle
//                       cx="36"
//                       cy="36"
//                       r={ringRadius}
//                       fill="none"
//                       stroke="rgba(148,163,184,0.18)"
//                       strokeWidth="6"
//                     />
//                     <circle
//                       cx="36"
//                       cy="36"
//                       r={ringRadius}
//                       fill="none"
//                       stroke={pred.state === "COOLDOWN" ? "#f59e0b" : "#22c55e"}
//                       strokeWidth="6"
//                       strokeLinecap="round"
//                       strokeDasharray={ringCircumference}
//                       strokeDashoffset={ringOffset}
//                       style={{ transition: "stroke-dashoffset 0.08s linear" }}
//                     />
//                   </svg>
//                   <div className="ring-text">
//                     {Math.round((pred.hold_progress || 0) * 100)}%
//                   </div>
//                 </div>
//               </div>

//               <div className="conf-row">
//                 <div className="conf-meta">
//                   <span>Model Confidence</span>
//                   <strong>{(pred.confidence * 100).toFixed(0)}%</strong>
//                 </div>
//                 <div className="conf-track">
//                   <div
//                     className="conf-fill"
//                     style={{ width: `${Math.round((pred.confidence || 0) * 100)}%` }}
//                   />
//                 </div>
//               </div>
//             </div>

//             {/* Formed Text Card */}
//             <div className="glass-card">
//               <div className="card-label">
//                 <span>Formed Text</span>
//                 <button className="btn btn-ghost" onClick={handleCopy} disabled={!pred.full_text}>
//                   {copied ? "Copied!" : "Copy"}
//                 </button>
//               </div>

//               <div className="transcript-box">
//                 {pred.committed_text && <span>{pred.committed_text} </span>}
//                 {pred.current_buffer && (
//                   <span className="transcript-buffer">{pred.current_buffer}</span>
//                 )}
//                 {!pred.full_text && (
//                   <span className="transcript-placeholder">
//                     Show a sign and hold steady to build words &amp; sentences...
//                   </span>
//                 )}
//               </div>

//               <div className="action-grid">
//                 <button
//                   className="btn btn-primary"
//                   onClick={() => speakText(pred.full_text, speechRate)}
//                 >
//                   <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
//                     <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
//                     <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
//                     <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
//                   </svg>
//                   Speak
//                 </button>
//                 <button
//                   className={`btn ${autoSpeak ? "btn-accent" : ""}`}
//                   onClick={() => setAutoSpeak((v) => !v)}
//                 >
//                   Auto-Speak: {autoSpeak ? "ON" : "OFF"}
//                 </button>
//                 <button className="btn" onClick={() => sendControl("space")}>
//                   Space
//                 </button>
//                 <button className="btn" onClick={() => sendControl("backspace")}>
//                   Backspace
//                 </button>
//                 <button className="btn btn-danger span-2" onClick={() => sendControl("clear")}>
//                   Clear Transcript
//                 </button>
//               </div>
//             </div>

//             {/* Settings Card */}
//             <div className="glass-card">
//               <div className="card-label">
//                 <span>Detection &amp; Speech Settings</span>
//               </div>

//               <div className="settings-list">
//                 <div className="slider-item">
//                   <div className="slider-head">
//                     <span>Confidence Threshold</span>
//                     <strong>{(threshold * 100).toFixed(0)}%</strong>
//                   </div>
//                   <input
//                     type="range"
//                     min="0.4"
//                     max="0.95"
//                     step="0.05"
//                     value={threshold}
//                     onChange={(e) => setThreshold(parseFloat(e.target.value))}
//                   />
//                 </div>

//                 <div className="slider-item">
//                   <div className="slider-head">
//                     <span>Hold-to-Confirm Time</span>
//                     <strong>{holdTime.toFixed(1)}s</strong>
//                   </div>
//                   <input
//                     type="range"
//                     min="0.3"
//                     max="2.0"
//                     step="0.1"
//                     value={holdTime}
//                     onChange={(e) => setHoldTime(parseFloat(e.target.value))}
//                   />
//                 </div>

//                 <div className="slider-item">
//                   <div className="slider-head">
//                     <span>Cooldown Duration</span>
//                     <strong>{cooldown.toFixed(1)}s</strong>
//                   </div>
//                   <input
//                     type="range"
//                     min="0.3"
//                     max="2.0"
//                     step="0.1"
//                     value={cooldown}
//                     onChange={(e) => setCooldown(parseFloat(e.target.value))}
//                   />
//                 </div>

//                 <div className="slider-item">
//                   <div className="slider-head">
//                     <span>TTS Speech Speed</span>
//                     <strong>{speechRate.toFixed(1)}x</strong>
//                   </div>
//                   <input
//                     type="range"
//                     min="0.6"
//                     max="1.6"
//                     step="0.1"
//                     value={speechRate}
//                     onChange={(e) => setSpeechRate(parseFloat(e.target.value))}
//                   />
//                 </div>
//               </div>
//             </div>
//           </aside>
//         </main>
//       </div>

//       {/* Supported Signs Modal */}
//       {showGuide && (
//         <div className="modal-backdrop" onClick={() => setShowGuide(false)}>
//           <div className="modal-card" onClick={(e) => e.stopPropagation()}>
//             <div className="modal-header">
//               <h2>Supported Signs</h2>
//               <button className="btn btn-ghost" onClick={() => setShowGuide(false)}>
//                 Close
//               </button>
//             </div>
//             <div className="card-label"><span>Alphanumeric (36 Classes)</span></div>
//             <div className="chip-grid">
//               <span className="sign-chip">A – Z (Letters)</span>
//               <span className="sign-chip">0 – 9 (Numbers)</span>
//             </div>
//             <div className="card-label"><span>Static Words (18 Classes)</span></div>
//             <div className="chip-grid">
//               {TRAINED_WORDS.map((w) => (
//                 <span key={w} className="sign-chip">{w.toUpperCase()}</span>
//               ))}
//             </div>
//           </div>
//         </div>
//       )}
//     </div>
//   );
// }

// function drawOverlay(ctx, w, h, hands, pred, mirror) {
//   ctx.clearRect(0, 0, w, h);

//   for (const hand of hands) {
//     const px = (p) => (mirror ? (1 - p.x) * w : p.x * w);
//     const py = (p) => p.y * h;

//     // Glowing green bones
//     ctx.save();
//     ctx.strokeStyle = "#22c55e";
//     ctx.lineWidth = 3;
//     ctx.shadowColor = "rgba(34, 197, 94, 0.65)";
//     ctx.shadowBlur = 8;
//     for (const [a, b] of HAND_CONNECTIONS) {
//       ctx.beginPath();
//       ctx.moveTo(px(hand[a]), py(hand[a]));
//       ctx.lineTo(px(hand[b]), py(hand[b]));
//       ctx.stroke();
//     }
//     ctx.restore();

//     // Red joints with white rim
//     for (const p of hand) {
//       ctx.beginPath();
//       ctx.arc(px(p), py(p), 4.5, 0, Math.PI * 2);
//       ctx.fillStyle = "#ef4444";
//       ctx.fill();
//       ctx.lineWidth = 1.5;
//       ctx.strokeStyle = "#ffffff";
//       ctx.stroke();
//     }
//   }

//   // On-canvas Hold-to-Confirm ring (bottom-right)
//   if (pred.hold_progress > 0) {
//     const cx = w - 38;
//     const cy = h - 38;
//     const r = 20;
//     ctx.beginPath();
//     ctx.arc(cx, cy, r, 0, Math.PI * 2);
//     ctx.strokeStyle = "rgba(255, 255, 255, 0.22)";
//     ctx.lineWidth = 5;
//     ctx.stroke();

//     ctx.beginPath();
//     ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * pred.hold_progress);
//     ctx.strokeStyle = "#22c55e";
//     ctx.lineWidth = 5;
//     ctx.stroke();
//   }
// }

import { useEffect, useRef, useState } from "react";
import { FilesetResolver, HandLandmarker } from "@mediapipe/tasks-vision";
import "./App.css";

// const WS_URL = "ws://localhost:8000/ws/predict";
const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws/predict";
const TRAINED_WORDS = [
  "I", "apple", "can", "get", "good", "have", "help", "how", "like",
  "love", "my", "no", "sorry", "thank-you", "want", "yes", "you", "your",
];

const HAND_CONNECTIONS = [
  [0, 1], [1, 2], [2, 3], [3, 4],
  [0, 5], [5, 6], [6, 7], [7, 8],
  [5, 9], [9, 10], [10, 11], [11, 12],
  [9, 13], [13, 14], [14, 15], [15, 16],
  [13, 17], [17, 18], [18, 19], [19, 20],
  [0, 17],
];

const WAVE_HEIGHTS = [
  18, 30, 22, 48, 35, 68, 52, 85, 42, 60, 95, 72, 40, 28, 55, 78, 45, 32,
  62, 88, 50, 36, 70, 92, 64, 42, 30, 58, 76, 48, 25, 40, 22, 16,
];

function formatTime(date = new Date()) {
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

export default function App() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const wsRef = useRef(null);
  const landmarkerRef = useRef(null);
  const rafRef = useRef(null);
  const lastSentRef = useRef(0);
  const sentAtRef = useRef(0);
  const fpsFramesRef = useRef(0);
  const fpsStartRef = useRef(performance.now());

  const [activeTab, setActiveTab] = useState("workspace");
  const [wsStatus, setWsStatus] = useState("connecting");
  const [camReady, setCamReady] = useState(false);
  const [modelReady, setModelReady] = useState(false);
  const [fps, setFps] = useState(0);
  const [latencyMs, setLatencyMs] = useState(0);
  const [mirror, setMirror] = useState(true);
  const [showNumbers, setShowNumbers] = useState(true);
  const [paused, setPaused] = useState(false);

  const [mode, setMode] = useState("letters");
  const [threshold, setThreshold] = useState(0.75);
  const [holdTime, setHoldTime] = useState(0.8);
  const [cooldown, setCooldown] = useState(1.0);

  const [voices, setVoices] = useState([]);
  const [voiceName, setVoiceName] = useState("");
  const [volume, setVolume] = useState(1.0);
  const [speechRate, setSpeechRate] = useState(1.0);
  const [autoSpeak, setAutoSpeak] = useState(true);
  const [isSpeaking, setIsSpeaking] = useState(false);

  const [history, setHistory] = useState([]);
  const [pred, setPred] = useState({
    state: "IDLE",
    label: null,
    type: null,
    confidence: 0,
    hold_progress: 0,
    committed_text: "",
    current_buffer: "",
    full_text: "",
  });

  const mirrorRef = useRef(mirror);
  mirrorRef.current = mirror;
  const showNumbersRef = useRef(showNumbers);
  showNumbersRef.current = showNumbers;
  const pausedRef = useRef(paused);
  pausedRef.current = paused;
  const autoSpeakRef = useRef(autoSpeak);
  autoSpeakRef.current = autoSpeak;
  const voiceRef = useRef({ voiceName, volume, speechRate });
  voiceRef.current = { voiceName, volume, speechRate };

  function speakText(text) {
    if (!text || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    const { voiceName: vName, volume: vol, speechRate: rate } = voiceRef.current;
    const match = window.speechSynthesis.getVoices().find((v) => v.name === vName);
    if (match) utter.voice = match;
    utter.volume = vol;
    utter.rate = rate;
    utter.onstart = () => setIsSpeaking(true);
    utter.onend = () => setIsSpeaking(false);
    utter.onerror = () => setIsSpeaking(false);
    window.speechSynthesis.speak(utter);
  }

  // Load browser TTS voices
  useEffect(() => {
    if (!("speechSynthesis" in window)) return;
    const loadVoices = () => {
      const list = window.speechSynthesis.getVoices();
      setVoices(list);
      if (list.length > 0 && !voiceName) {
        const preferred = list.find((v) => v.lang.startsWith("en")) || list[0];
        setVoiceName(preferred.name);
      }
    };
    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
  }, [voiceName]);

  // 1. Auto-reconnecting WebSocket
  useEffect(() => {
    let closedByUser = false;
    let retryTimer = null;

    function connect() {
      setWsStatus("connecting");
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => setWsStatus("connected");
      ws.onmessage = (e) => {
        if (sentAtRef.current) {
          setLatencyMs(Math.max(1, Math.round(performance.now() - sentAtRef.current)));
        }
        const data = JSON.parse(e.data);
        setPred(data);

        if (data.finalized_word) {
          setHistory((prev) => [
            { time: formatTime(), word: data.finalized_word },
            ...prev.slice(0, 19),
          ]);
          if (autoSpeakRef.current) speakText(data.finalized_word);
        }
      };
      ws.onerror = () => ws.close();
      ws.onclose = () => {
        setWsStatus("disconnected");
        if (!closedByUser) retryTimer = setTimeout(connect, 2000);
      };
    }

    connect();
    return () => {
      closedByUser = true;
      if (retryTimer) clearTimeout(retryTimer);
      if (wsRef.current) wsRef.current.close();
    };
  }, []);

  // 2. Sync settings to FastAPI
  useEffect(() => {
    const ws = wsRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(
        JSON.stringify({
          type: "config",
          mode,
          alpha_threshold: threshold,
          word_threshold: Math.max(0.5, threshold - 0.05),
          hold_time: holdTime,
          cooldown_time: cooldown,
        })
      );
    }
  }, [mode, threshold, holdTime, cooldown, wsStatus]);

  // 3. Webcam + MediaPipe Loop
  useEffect(() => {
    let stream = null;
    let cancelled = false;

    async function init() {
      // 1. Start webcam immediately so video appears right away
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 640 }, height: { ideal: 480 }, facingMode: "user" },
          audio: false,
        });
        if (cancelled) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        const video = videoRef.current;
        video.srcObject = stream;
        await video.play();
        setCamReady(true);
      } catch (err) {
        console.error("Camera error:", err);
        return;
      }

      // 2. Load MediaPipe HandLandmarker
      try {
        const vision = await FilesetResolver.forVisionTasks(
          "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/wasm"
        );
        const landmarker = await HandLandmarker.createFromOptions(vision, {
          baseOptions: { modelAssetPath: "/hand_landmarker.task" },
          runningMode: "VIDEO",
          numHands: 2,
          minHandDetectionConfidence: 0.5,
          minTrackingConfidence: 0.5,
        });
        if (cancelled) {
          landmarker.close();
          return;
        }
        landmarkerRef.current = landmarker;
        setModelReady(true);
      } catch (err) {
        console.error("MediaPipe error:", err);
        return;
      }

      // 3. Frame processing loop
      const loop = () => {
        if (cancelled) return;
        const v = videoRef.current;
        const c = canvasRef.current;
        const lm = landmarkerRef.current;

        if (!pausedRef.current && v && c && lm && v.readyState >= 2) {
          const w = v.videoWidth || 640;
          const h = v.videoHeight || 480;
          if (c.width !== w || c.height !== h) {
            c.width = w;
            c.height = h;
          }

          const nowMs = performance.now();
          fpsFramesRef.current += 1;
          if (nowMs - fpsStartRef.current >= 1000) {
            setFps(fpsFramesRef.current);
            fpsFramesRef.current = 0;
            fpsStartRef.current = nowMs;
          }

          const res = lm.detectForVideo(v, nowMs);
          const detected = res.landmarks || [];
          drawStudioSkeleton(
            c.getContext("2d"),
            w,
            h,
            detected,
            mirrorRef.current,
            showNumbersRef.current
          );

          if (
            wsRef.current &&
            wsRef.current.readyState === WebSocket.OPEN &&
            nowMs - lastSentRef.current >= 50
          ) {
            lastSentRef.current = nowMs;
            sentAtRef.current = nowMs;
            const landmarks = detected.map((hand) => hand.map((p) => [p.x, p.y, p.z]));
            const handedness = (res.handednesses || []).map(
              (hd) => hd?.[0]?.categoryName || "Right"
            );
            wsRef.current.send(
              JSON.stringify({
                type: "frame",
                timestamp: nowMs / 1000,
                width: w,
                height: h,
                landmarks,
                handedness,
              })
            );
          }
        }
        rafRef.current = requestAnimationFrame(loop);
      };
      rafRef.current = requestAnimationFrame(loop);
    }

    init().catch((err) => console.error("Init error:", err));

    return () => {
      cancelled = true;
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
      if (landmarkerRef.current) landmarkerRef.current.close();
      if (stream) stream.getTracks().forEach((t) => t.stop());
    };
  }, []);

  function sendControl(action) {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: "control", action }));
    }
  }

  const featureCount = mode === "words" ? 129 : 63;
  const ringR = 44;
  const ringC = 2 * Math.PI * ringR;
  const ringOffset = ringC * (1 - (pred.hold_progress || 0));
  const holdElapsed = ((pred.hold_progress || 0) * holdTime).toFixed(1);
  const spelledPreview = pred.full_text
    ? `[${pred.full_text.split("").join("-")}] • Detected Phrase`
    : "[Waiting for signs] • Hold steady to commit";

  return (
    <div className="studio-root">
      {/* Top Header Bar */}
      <header className="studio-topbar">
        <div className="topbar-left">
          <div className="brand-mark">
            <div className="brand-logo">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                <path d="M5 17L11 5" stroke="#60a5fa" strokeWidth="2.6" strokeLinecap="round" />
                <path d="M10 19L16 7" stroke="#38bdf8" strokeWidth="2.6" strokeLinecap="round" />
                <path d="M15 17L19 9" stroke="#34d399" strokeWidth="2.6" strokeLinecap="round" />
              </svg>
            </div>
            <div>
              <div className="brand-name">SignLanguage Studio</div>
              <div className="brand-ver">v2.4 • Phase 2</div>
            </div>
          </div>

          <div className="topbar-pills">
            <span className={`top-pill ${camReady ? "" : "err"}`}>
              <span className={`pill-dot ${camReady ? "green" : "red"}`} />
              Live Camera Feed
            </span>
            <span className={`top-pill ${modelReady ? "active-green" : ""}`}>
              <span className={`pill-dot ${modelReady ? "green" : ""}`} />
              MediaPipe Active ({featureCount} Landmarks)
            </span>
            <span className={`top-pill ${wsStatus === "connected" ? "" : "err"}`}>
              <span className={`pill-dot ${wsStatus === "connected" ? "blue" : "red"}`} />
              {wsStatus === "connected" ? "API & TTS Connected" : `API ${wsStatus}`}
            </span>
          </div>
        </div>

        <div className="topbar-right">
          <span className="telemetry">
            {fps || 30} FPS • {latencyMs || 12}ms Latency
          </span>
          <div className="icon-group">
            <button
              className={`icon-btn ${mirror ? "active" : ""}`}
              title="Toggle Mirror"
              onClick={() => setMirror((v) => !v)}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="4" width="18" height="16" rx="2" />
              </svg>
            </button>
            <button
              className={`icon-btn ${showNumbers ? "active" : ""}`}
              title="Toggle Landmark Numbers"
              onClick={() => setShowNumbers((v) => !v)}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="3" y="4" width="18" height="16" rx="2" />
                <line x1="12" y1="4" x2="12" y2="20" />
              </svg>
            </button>
          </div>
        </div>
      </header>

      {/* Main Studio Body */}
      <div className="studio-body">
        {/* Left Navigation Rail */}
        <aside className="left-rail">
          <nav className="rail-nav">
            <button
              className={`rail-item ${activeTab === "workspace" ? "active" : ""}`}
              onClick={() => setActiveTab("workspace")}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <path d="M23 7l-7 5 7 5V7z" />
                <rect x="1" y="5" width="15" height="14" rx="2" />
              </svg>
              <span>Workspace</span>
            </button>

            <button
              className={`rail-item ${activeTab === "dictionary" ? "active" : ""}`}
              onClick={() => setActiveTab("dictionary")}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
              </svg>
              <span>Word Dictionary</span>
            </button>

            <button
              className={`rail-item ${activeTab === "calibration" ? "active" : ""}`}
              onClick={() => {
                setActiveTab("workspace");
                document.getElementById("calib-card")?.scrollIntoView({ behavior: "smooth" });
              }}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <line x1="4" y1="21" x2="4" y2="14" /><line x1="4" y1="10" x2="4" y2="3" />
                <line x1="12" y1="21" x2="12" y2="12" /><line x1="12" y1="8" x2="12" y2="3" />
                <line x1="20" y1="21" x2="20" y2="16" /><line x1="20" y1="12" x2="20" y2="3" />
              </svg>
              <span>Calibration</span>
            </button>

            <button
              className={`rail-item ${activeTab === "analytics" ? "active" : ""}`}
              onClick={() => setActiveTab("analytics")}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
              </svg>
              <span>Analytics</span>
            </button>

            <button
              className="rail-item"
              onClick={() => {
                setActiveTab("workspace");
                document.getElementById("history-card")?.scrollIntoView({ behavior: "smooth" });
              }}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <circle cx="12" cy="12" r="10" />
                <polyline points="12 6 12 12 16 14" />
              </svg>
              <span>History</span>
            </button>

            <button
              className="rail-item"
              onClick={() => {
                setActiveTab("workspace");
                document.getElementById("tts-card")?.scrollIntoView({ behavior: "smooth" });
              }}
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <path d="M12 1v22M8 5v14M16 5v14M4 9v6M20 9v6" />
              </svg>
              <span>Audio Settings</span>
            </button>
          </nav>

          <div className="rail-bottom">
            <button className="rail-item" onClick={() => setActiveTab("dictionary")}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                <circle cx="12" cy="12" r="3" />
                <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" />
              </svg>
              <span>Settings</span>
            </button>
            <div className="user-avatar" title="Rasheed">RA</div>
          </div>
        </aside>

        {/* Main Workspace Grid */}
        <div className="studio-main-wrap">
          <main className="studio-grid">
            {/* Left Stage: Live Webcam Feed */}
            <section className="studio-card video-card">
              <div className="card-title-row">
                <div className="card-title">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M23 7l-7 5 7 5V7z" />
                    <rect x="1" y="5" width="15" height="14" rx="2" />
                  </svg>
                  Live Webcam Feed (MediaPipe &amp; ONNX)
                </div>

                <div className="video-controls-mini">
                  <button
                    className={`mini-btn ${mirror ? "active" : ""}`}
                    onClick={() => setMirror((v) => !v)}
                  >
                    Mirror
                  </button>
                  <button
                    className={`mini-btn ${paused ? "active" : ""}`}
                    onClick={() => setPaused((v) => !v)}
                  >
                    {paused ? "Resume" : "Pause"}
                  </button>
                </div>
              </div>

              <div className="video-viewport">
                <video ref={videoRef} playsInline muted className={mirror ? "mirrored" : ""} />
                <canvas ref={canvasRef} />

                {/* Top-Left Telemetry Overlay */}
                <div className="hud-telemetry-pill">
                  [{featureCount} Landmarks Normalized • Confidence:{" "}
                  {(pred.confidence * 100).toFixed(1)}% • {fps || 30} FPS • {latencyMs || 12}ms Latency]
                </div>

                {/* Right-Side Floating Hold-to-Confirm & Cooldown Cards */}
                <div className="hud-right-stack">
                  <div className="hud-glass-box">
                    <div className="hud-box-head">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#34d399" strokeWidth="2.2">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                        <polyline points="22 4 12 14.01 9 11.01" />
                      </svg>
                      Hold-to-Confirm
                    </div>

                    <div className="hud-ring-box">
                      <svg width="104" height="104" viewBox="0 0 104 104">
                        <defs>
                          <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stopColor="#34d399" />
                            <stop offset="100%" stopColor="#38bdf8" />
                          </linearGradient>
                        </defs>
                        <circle
                          cx="52"
                          cy="52"
                          r={ringR}
                          fill="none"
                          stroke="rgba(255,255,255,0.14)"
                          strokeWidth="7"
                        />
                        <circle
                          cx="52"
                          cy="52"
                          r={ringR}
                          fill="none"
                          stroke="url(#ringGrad)"
                          strokeWidth="7"
                          strokeLinecap="round"
                          strokeDasharray={ringC}
                          strokeDashoffset={ringOffset}
                          style={{ transition: "stroke-dashoffset 0.08s linear" }}
                        />
                      </svg>
                      <div className="hud-ring-center">
                        <span className="hud-ring-time">
                          {pred.hold_progress > 0 ? `${holdElapsed}s` : `${holdTime.toFixed(1)}s`}
                        </span>
                        <span className="hud-ring-sub">
                          {pred.label ? pred.label.toUpperCase() : "Hold"}
                        </span>
                      </div>
                    </div>

                    <div className="hud-confirmed-row">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="#34d399">
                        <circle cx="12" cy="12" r="10" />
                        <path d="M9 12l2 2 4-4" stroke="#062c20" strokeWidth="2.2" fill="none" strokeLinecap="round" />
                      </svg>
                      {Math.round((pred.hold_progress || 0) * 100)}% Confirmed
                    </div>
                  </div>

                  <div className="hud-glass-box">
                    <div className="hud-box-head">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#60a5fa" strokeWidth="2">
                        <path d="M12 2v20M2 12h20M4.93 4.93l14.14 14.14M19.07 4.93L4.93 19.07" />
                      </svg>
                      Cooldown Status
                    </div>
                    <div className="hud-cooldown-body">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#93c5fd" strokeWidth="1.8">
                        <path d="M12 2v20M2 12h20M4.93 4.93l14.14 14.14M19.07 4.93L4.93 19.07" />
                      </svg>
                      <div>
                        <strong>Cooldown: {cooldown.toFixed(1)}s</strong>
                        <span>({pred.state === "COOLDOWN" ? "Cooling..." : "Ready"})</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Bottom Center Pill */}
                <div className="hud-bottom-pill">
                  MediaPipe {featureCount}-Landmark Extraction &amp; Normalization
                </div>
              </div>
            </section>

            {/* Right Inspector Column */}
            <aside className="right-stack">
              {/* 1. Formed Text */}
              <div className="studio-card">
                <div className="card-title-row">
                  <div className="card-title">
                    <span style={{ fontWeight: 700, fontSize: "0.95rem", color: "#94a3b8" }}>T</span>
                    Formed Text
                  </div>
                  <div className="video-controls-mini">
                    <button className="mini-btn" onClick={() => sendControl("space")}>Space</button>
                    <button className="mini-btn" onClick={() => sendControl("backspace")}>⌫</button>
                    <button className="mini-btn" onClick={() => sendControl("clear")}>Clear</button>
                  </div>
                </div>

                <div className="formed-display">
                  <div className="formed-big">
                    {pred.committed_text && <span>{pred.committed_text} </span>}
                    {pred.current_buffer && <span className="buffer">{pred.current_buffer}</span>}
                    {!pred.full_text && <span className="placeholder">READY TO SIGN</span>}
                  </div>
                  <div className="formed-sub">{spelledPreview}</div>
                </div>
              </div>

              {/* 2. Hybrid Word Builder */}
              <div className="studio-card">
                <div className="card-title-row">
                  <div className="card-title">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
                    </svg>
                    Hybrid Word Builder
                  </div>
                </div>

                <div className="mode-cards">
                  <button
                    className={`mode-card ${mode === "letters" ? "active" : ""}`}
                    onClick={() => setMode("letters")}
                  >
                    <div className="mode-card-title">Letters A–Z (Spelling)</div>
                    <div className="mode-card-sub">
                      {mode === "letters" ? "Spelling mode active" : "Finger spelling"}
                    </div>
                  </button>

                  <button
                    className={`mode-card ${mode === "words" ? "active" : ""}`}
                    onClick={() => setMode("words")}
                  >
                    <div className="mode-card-title">Static Words (Whole Word)</div>
                    <div className="mode-card-sub">
                      {mode === "words" ? "Word mode active" : "Immediate recognition"}
                    </div>
                  </button>
                </div>

                <div className="mode-sub-pills">
                  <button
                    className={mode === "auto" ? "active" : ""}
                    onClick={() => setMode("auto")}
                  >
                    Auto Hybrid
                  </button>
                  <button
                    className={mode === "numbers" ? "active" : ""}
                    onClick={() => setMode("numbers")}
                  >
                    Numbers 0–9
                  </button>
                </div>
              </div>

              {/* 3. Text-to-Speech Audio Output */}
              <div className="studio-card" id="tts-card">
                <div className="card-title-row">
                  <div className="card-title">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                      <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
                      <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
                    </svg>
                    Text-to-Speech (TTS) Audio Output
                  </div>
                </div>

                <div className="waveform-box">
                  <button
                    className="wave-speaker"
                    onClick={() => speakText(pred.full_text)}
                    title="Speak now"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                      <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
                    </svg>
                  </button>
                  <div className={`wave-bars ${isSpeaking ? "speaking" : ""}`}>
                    {WAVE_HEIGHTS.map((h, i) => (
                      <span
                        key={i}
                        className="wave-bar"
                        style={{
                          height: `${Math.max(18, Math.round((h / 100) * 32))}px`,
                          animationDelay: `${(i % 7) * 0.08}s`,
                        }}
                      />
                    ))}
                  </div>
                </div>

                <button
                  className="speak-main-btn"
                  onClick={() => speakText(pred.full_text)}
                >
                  Speak Text (TTS)
                </button>

                <div className="tts-bottom-row">
                  <select
                    className="voice-select"
                    value={voiceName}
                    onChange={(e) => setVoiceName(e.target.value)}
                  >
                    {voices.length === 0 && <option value="">System Default Voice</option>}
                    {voices.map((v) => (
                      <option key={v.name} value={v.name}>
                        {v.name} ({v.lang})
                      </option>
                    ))}
                  </select>

                  <div className="stepper" title="Volume">
                    <span>Vol</span>
                    <button onClick={() => setVolume((v) => Math.max(0.1, +(v - 0.1).toFixed(1)))}>−</button>
                    <button onClick={() => setVolume((v) => Math.min(1.0, +(v + 0.1).toFixed(1)))}>+</button>
                  </div>

                  <div className="stepper" title="Speed">
                    <span>{speechRate.toFixed(1)}x</span>
                    <button onClick={() => setSpeechRate((r) => Math.max(0.6, +(r - 0.1).toFixed(1)))}>−</button>
                    <button onClick={() => setSpeechRate((r) => Math.min(1.6, +(r + 0.1).toFixed(1)))}>+</button>
                  </div>

                  <div className="auto-tts-wrap" onClick={() => setAutoSpeak((v) => !v)}>
                    <span>Auto-TTS</span>
                    <div className={`toggle-switch ${autoSpeak ? "on" : ""}`}>
                      <div className="toggle-knob" />
                    </div>
                  </div>
                </div>
              </div>

              {/* 4. Debounce Calibration */}
              <div className="studio-card" id="calib-card">
                <div className="card-title-row">
                  <div className="card-title">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <rect x="3" y="4" width="18" height="16" rx="2" />
                      <line x1="7" y1="9" x2="17" y2="9" />
                      <line x1="7" y1="15" x2="17" y2="15" />
                    </svg>
                    Debounce Calibration
                  </div>
                </div>

                <div className="calib-list">
                  <div className="calib-row">
                    <span>Hold Duration:</span>
                    <input
                      className="studio-slider"
                      type="range"
                      min="0.3"
                      max="2.0"
                      step="0.1"
                      value={holdTime}
                      onChange={(e) => setHoldTime(parseFloat(e.target.value))}
                    />
                    <span className="calib-val">{holdTime.toFixed(1)}s</span>
                  </div>

                  <div className="calib-row">
                    <span>Cooldown Interval:</span>
                    <input
                      className="studio-slider"
                      type="range"
                      min="0.3"
                      max="2.0"
                      step="0.1"
                      value={cooldown}
                      onChange={(e) => setCooldown(parseFloat(e.target.value))}
                    />
                    <span className="calib-val">{cooldown.toFixed(1)}s</span>
                  </div>

                  <div className="calib-row">
                    <span>Confidence Threshold:</span>
                    <input
                      className="studio-slider"
                      type="range"
                      min="0.4"
                      max="0.95"
                      step="0.05"
                      value={threshold}
                      onChange={(e) => setThreshold(parseFloat(e.target.value))}
                    />
                    <span className="calib-val">{Math.round(threshold * 100)}%</span>
                  </div>
                </div>
              </div>

              {/* 5. Recent Transcript / History */}
              <div className="studio-card" id="history-card">
                <div className="card-title-row">
                  <div className="card-title">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10" />
                      <polyline points="12 6 12 12 16 14" />
                    </svg>
                    Recent Transcript / History
                  </div>
                  {history.length > 0 && (
                    <button className="mini-btn" onClick={() => setHistory([])}>Clear</button>
                  )}
                </div>

                <div className="history-list">
                  {history.length === 0 ? (
                    <div style={{ color: "#475569" }}>No committed phrases yet.</div>
                  ) : (
                    history.map((item, idx) => (
                      <div className="history-row" key={idx}>
                        <span className="history-time">{item.time}</span>
                        <span>•</span>
                        <span className="history-word">{item.word}</span>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </aside>
          </main>

          {/* Footer Status Bar */}
          <footer className="studio-footer">
            <span>
              Inference Engine: ONNX MLP + MediaPipe • React Workspace • HTML5 Canvas Overlay • v2.4.0
            </span>
            <span>Mode: {mode.toUpperCase()}</span>
          </footer>
        </div>
      </div>

      {/* Dictionary / Analytics Modal */}
      {(activeTab === "dictionary" || activeTab === "analytics") && (
        <div className="modal-overlay" onClick={() => setActiveTab("workspace")}>
          <div className="modal-box" onClick={(e) => e.stopPropagation()}>
            <div className="card-title-row">
              <div className="card-title">
                {activeTab === "dictionary" ? "Supported Word & Sign Dictionary" : "Session Analytics"}
              </div>
              <button className="mini-btn" onClick={() => setActiveTab("workspace")}>Close</button>
            </div>

            {activeTab === "dictionary" ? (
              <>
                <div style={{ fontSize: "0.78rem", color: "#94a3b8" }}>Alphanumeric Model (36 classes)</div>
                <div className="chip-wrap">
                  <span className="dict-chip">A – Z (26 Letters)</span>
                  <span className="dict-chip">0 – 9 (10 Numbers)</span>
                </div>
                <div style={{ fontSize: "0.78rem", color: "#94a3b8" }}>Static Words Model (18 classes)</div>
                <div className="chip-wrap">
                  {TRAINED_WORDS.map((w) => (
                    <span className="dict-chip" key={w}>{w.toUpperCase()}</span>
                  ))}
                </div>
              </>
            ) : (
              <div className="calib-list" style={{ marginTop: 8 }}>
                <div className="history-row"><span>Camera Frame Rate:</span><strong>{fps} FPS</strong></div>
                <div className="history-row"><span>WebSocket Round-Trip:</span><strong>{latencyMs} ms</strong></div>
                <div className="history-row"><span>Active Feature Vector:</span><strong>{featureCount} floats</strong></div>
                <div className="history-row"><span>Committed Phrases This Session:</span><strong>{history.length}</strong></div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function drawStudioSkeleton(ctx, w, h, hands, mirror, showNumbers) {
  ctx.clearRect(0, 0, w, h);

  for (const hand of hands) {
    const px = (p) => (mirror ? (1 - p.x) * w : p.x * w);
    const py = (p) => p.y * h;

    // Glowing emerald-cyan bones
    ctx.save();
    ctx.strokeStyle = "#34d399";
    ctx.lineWidth = 2.6;
    ctx.shadowColor = "rgba(52, 211, 153, 0.75)";
    ctx.shadowBlur = 10;
    for (const [a, b] of HAND_CONNECTIONS) {
      ctx.beginPath();
      ctx.moveTo(px(hand[a]), py(hand[a]));
      ctx.lineTo(px(hand[b]), py(hand[b]));
      ctx.stroke();
    }
    ctx.restore();

    // Glowing colored joints + landmark index numbers
    hand.forEach((p, idx) => {
      const x = px(p);
      const y = py(p);
      const isTip = idx === 4 || idx === 8 || idx === 12 || idx === 16 || idx === 20;
      const fill = isTip ? "#fb923c" : idx === 0 ? "#34d399" : "#38bdf8";

      ctx.beginPath();
      ctx.arc(x, y, isTip ? 5.5 : 4.2, 0, Math.PI * 2);
      ctx.fillStyle = fill;
      ctx.fill();
      ctx.lineWidth = 1.6;
      ctx.strokeStyle = "#ffffff";
      ctx.stroke();

      if (showNumbers) {
        ctx.font = "600 11px Inter, sans-serif";
        ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
        ctx.fillText(String(idx), x + 7, y - 4);
      }
    });
  }
}