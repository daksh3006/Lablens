"use client";

import { useEffect, useRef } from "react";
import { useReducedMotion } from "framer-motion";

export interface LineSpiralProps {
  colors?: string[];
  lines?: number;
  layers?: number;
  twist?: number;
  speed?: number;
  spin?: number;
  streaks?: number;
  glow?: number;
  mouseInteraction?: boolean;
  clickBurst?: boolean;
  colorSpread?: number;
  colorSpeed?: number;
  direction?: "clockwise" | "counterclockwise";
  thickness?: number;
  warp?: number;
  depth?: number;
  blur?: number;
  brightness?: number;
  grain?: number;
  fade?: number;
  variation?: number;
  opacity?: number;
  intro?: boolean;
  mouseStrength?: number;
  lightMode?: boolean;
  paused?: boolean;
  className?: string;
}

function hexToRgb(hex: string): [number, number, number] {
  const clean = hex.replace("#", "").trim();
  const full =
    clean.length === 3
      ? clean
          .split("")
          .map((c) => c + c)
          .join("")
      : clean.padEnd(6, "0").slice(0, 6);
  const num = parseInt(full, 16);
  if (Number.isNaN(num)) return [16, 185, 129];
  return [(num >> 16) & 255, (num >> 8) & 255, num & 255];
}

function lerpColor(
  palette: [number, number, number][],
  t: number
): [number, number, number] {
  const n = palette.length;
  if (n === 0) return [16, 185, 129];
  if (n === 1) return palette[0];
  const wrapped = ((t % 1) + 1) % 1;
  const scaled = wrapped * n;
  const i0 = Math.floor(scaled) % n;
  const i1 = (i0 + 1) % n;
  const f = scaled - Math.floor(scaled);
  const c0 = palette[i0];
  const c1 = palette[i1];
  return [
    Math.round(c0[0] + (c1[0] - c0[0]) * f),
    Math.round(c0[1] + (c1[1] - c0[1]) * f),
    Math.round(c0[2] + (c1[2] - c0[2]) * f),
  ];
}

/**
 * Interactive 3D spiraling tunnel lines background inspired by React Bits LineSpiral.
 */
export default function LineSpiral({
  colors = ["#ffffff", "#94a3b8", "#10b981"],
  lines = 5,
  layers = 3,
  twist = 1,
  speed = 1,
  spin = 0.2,
  streaks = 0.6,
  glow = 0.6,
  mouseInteraction = true,
  clickBurst = true,
  colorSpread = 1,
  colorSpeed = 0.15,
  direction = "clockwise",
  thickness = 1,
  warp = 0.5,
  depth = 1,
  blur = 0.35,
  brightness = 1,
  grain = 0,
  fade = 0,
  variation = 0,
  opacity = 1,
  intro = true,
  mouseStrength = 1,
  lightMode = false,
  paused = false,
  className = "",
}: LineSpiralProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const prefersReduced = useReducedMotion();

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const palette = colors.map(hexToRgb);
    const dirSign = direction === "counterclockwise" ? -1 : 1;

    let width = 0;
    let height = 0;
    let maxR = 1;
    let dpr = 1;

    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, rect.width || window.innerWidth);
      height = Math.max(1, rect.height || window.innerHeight);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      maxR = Math.hypot(width * 0.55, height * 0.55);
    };

    resize();
    window.addEventListener("resize", resize);

    const mouse = {
      x: width * 0.5,
      y: height * 0.5,
      tx: width * 0.5,
      ty: height * 0.5,
      active: false,
    };

    const bursts: { t: number }[] = [];

    const onMouseMove = (e: MouseEvent) => {
      if (!mouseInteraction) return;
      const rect = canvas.getBoundingClientRect();
      mouse.tx = e.clientX - rect.left;
      mouse.ty = e.clientY - rect.top;
      mouse.active = true;
    };

    const onMouseLeave = () => {
      mouse.active = false;
    };

    const onClick = () => {
      if (!clickBurst) return;
      bursts.push({ t: 0 });
    };

    window.addEventListener("mousemove", onMouseMove, { passive: true });
    window.addEventListener("mouseleave", onMouseLeave);
    window.addEventListener("click", onClick);

    const startTime = performance.now();
    let lastTime = startTime;
    let accumTime = 0;
    let rafId = 0;

    const drawFrame = (now: number) => {
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;
      if (!paused && !prefersReduced) {
        accumTime += dt * speed;
      }

      // Smooth cursor tracking
      mouse.x += (mouse.tx - mouse.x) * 0.08;
      mouse.y += (mouse.ty - mouse.y) * 0.08;

      // Update click burst shockwaves
      let speedBoost = 0;
      for (let i = bursts.length - 1; i >= 0; i--) {
        bursts[i].t += dt * 1.4;
        if (bursts[i].t < 0.6) {
          speedBoost += (1 - bursts[i].t / 0.6) * 1.1;
        }
        if (bursts[i].t > 1.6) bursts.splice(i, 1);
      }
      if (!paused && !prefersReduced && speedBoost > 0) {
        accumTime += dt * speedBoost;
      }

      const elapsed = (now - startTime) / 1000;
      const introProgress = intro ? Math.min(1, elapsed / 1.4) : 1;
      const introEase = 1 - Math.pow(1 - introProgress, 3);

      // Background clear
      ctx.globalCompositeOperation = "source-over";
      ctx.fillStyle = lightMode ? "#f8fafc" : "#050911";
      ctx.fillRect(0, 0, width, height);

      const cx = width * 0.5;
      const cy = height * 0.5;
      const depthScale = Math.max(0.35, depth);
      const segments = 76;

      if (!lightMode) {
        ctx.globalCompositeOperation = "lighter";
      }

      for (let layerIdx = 0; layerIdx < Math.max(1, layers); layerIdx++) {
        const layerRatio = layers > 1 ? layerIdx / (layers - 1) : 0.5;
        const layerPhase = layerIdx * 2.094 + variation * 0.7;
        const layerSpin = accumTime * spin * (0.65 + layerRatio * 0.6) * dirSign;

        for (let lineIdx = 0; lineIdx < Math.max(1, lines); lineIdx++) {
          const baseAngle =
            (lineIdx / Math.max(1, lines)) * Math.PI * 2 + layerPhase;

          const colorPos =
            ((lineIdx / Math.max(1, lines)) * colorSpread +
              layerRatio * 0.35 +
              accumTime * colorSpeed) %
            1;
          const [r, g, b] = lerpColor(palette, colorPos);

          let prevX = cx;
          let prevY = cy;

          for (let s = 1; s <= segments; s++) {
            const u = s / segments; // 0 (center) -> 1 (outer edge)
            // Endless forward tunnel progression
            const zProgress = (u + accumTime * 0.18 * (0.8 + layerRatio * 0.4)) % 1;
            const radius =
              Math.pow(u, 1.32) * maxR * introEase * (0.9 + layerRatio * 0.22);

            const spiralAngle =
              baseAngle +
              dirSign * twist * u * Math.PI * 2.15 +
              layerSpin +
              Math.sin(u * 5.0 - accumTime * 1.4 + layerIdx) * warp * 0.32;

            let x = cx + Math.cos(spiralAngle) * radius;
            let y = cy + Math.sin(spiralAngle) * radius;

            // Cursor bend & proximity brighten
            let cursorBoost = 0;
            if (mouseInteraction && mouse.active) {
              const dx = x - mouse.x;
              const dy = y - mouse.y;
              const dist = Math.hypot(dx, dy);
              const influenceR = 200;
              if (dist < influenceR && dist > 0.001) {
                const factor = (1 - dist / influenceR) * mouseStrength;
                const push = factor * 24;
                x += (dx / dist) * push;
                y += (dy / dist) * push;
                cursorBoost = factor * 0.85;
              }
            }

            // Click burst wave highlight
            let burstBoost = 0;
            for (const burst of bursts) {
              const waveU = burst.t * 0.85;
              const dWave = Math.abs(u - waveU);
              if (dWave < 0.14) {
                burstBoost += (1 - dWave / 0.14) * 0.9;
              }
            }

            // Racing streaks along each line
            const streakWave = Math.pow(
              Math.max(
                0,
                Math.sin((u * 4.5 - accumTime * 2.4 + lineIdx * 0.9 + layerIdx) * Math.PI)
              ),
              4
            );

            // Depth fade + edge fade
            const tunnelFade = Math.min(1, (u * 2.6) / depthScale) * (1 - fade * Math.pow(u, 3));
            const alpha = Math.min(
              1,
              Math.max(
                0.02,
                (0.14 +
                  0.16 * layerRatio +
                  streaks * 0.55 * streakWave +
                  cursorBoost * 0.55 +
                  burstBoost * 0.7) *
                  tunnelFade *
                  brightness *
                  opacity *
                  (0.75 + 0.25 * zProgress)
              )
            );

            const lineW =
              thickness *
              (0.65 + u * 2.1 + blur * u * 1.2 + streakWave * streaks * 1.3 + burstBoost * 1.4);

            ctx.beginPath();
            ctx.moveTo(prevX, prevY);
            ctx.lineTo(x, y);
            ctx.lineWidth = lineW;
            ctx.lineCap = "round";
            if (glow > 0 && !lightMode && (streakWave > 0.35 || cursorBoost > 0.2 || burstBoost > 0.2)) {
              ctx.shadowBlur = (10 + u * 12) * glow;
              ctx.shadowColor = `rgba(${r}, ${g}, ${b}, ${Math.min(0.9, alpha * 1.1)})`;
            } else {
              ctx.shadowBlur = 0;
            }
            ctx.strokeStyle = `rgba(${r}, ${g}, ${b}, ${alpha})`;
            ctx.stroke();

            prevX = x;
            prevY = y;
          }
        }
      }

      ctx.shadowBlur = 0;
      ctx.globalCompositeOperation = "source-over";

      // Subtle center depth vignette so tunnel fades cleanly into deep space
      if (!lightMode) {
        const radial = ctx.createRadialGradient(cx, cy, 0, cx, cy, maxR * 0.45);
        radial.addColorStop(0, "rgba(5, 9, 17, 0.88)");
        radial.addColorStop(1, "rgba(5, 9, 17, 0)");
        ctx.fillStyle = radial;
        ctx.fillRect(0, 0, width, height);
      }

      if (grain > 0) {
        ctx.fillStyle = `rgba(255,255,255,${Math.min(0.06, grain * 0.04)})`;
        for (let i = 0; i < 60; i++) {
          ctx.fillRect(Math.random() * width, Math.random() * height, 1.5, 1.5);
        }
      }

      if (!paused && !prefersReduced) {
        rafId = requestAnimationFrame(drawFrame);
      }
    };

    rafId = requestAnimationFrame(drawFrame);

    return () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener("resize", resize);
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseleave", onMouseLeave);
      window.removeEventListener("click", onClick);
    };
  }, [
    colors,
    lines,
    layers,
    twist,
    speed,
    spin,
    streaks,
    glow,
    mouseInteraction,
    clickBurst,
    colorSpread,
    colorSpeed,
    direction,
    thickness,
    warp,
    depth,
    blur,
    brightness,
    grain,
    fade,
    variation,
    opacity,
    intro,
    mouseStrength,
    lightMode,
    paused,
    prefersReduced,
  ]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none block h-full w-full ${className}`}
    />
  );
}
