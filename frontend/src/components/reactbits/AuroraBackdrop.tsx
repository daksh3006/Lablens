"use client";

import LineSpiral from "@/components/reactbits/LineSpiral";

/**
 * Full-viewport fixed React Bits LineSpiral background using the user's exact configuration.
 */
export function AuroraBackdrop() {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 -z-10 h-screen w-screen overflow-hidden bg-[#050911]"
    >
      <LineSpiral
        colors={["#ffffff", "#94a3b8", "#10b981"]}
        lines={5}
        layers={3}
        twist={1}
        speed={1}
        spin={0.2}
        streaks={0.6}
        glow={0.6}
        mouseInteraction
        clickBurst
        colorSpread={1}
        colorSpeed={0.15}
        direction="clockwise"
        thickness={1}
        warp={0.5}
        depth={1}
        blur={0.35}
        brightness={1}
        grain={0}
        fade={0}
        variation={0}
        opacity={1}
        intro
        mouseStrength={1}
        lightMode={false}
      />
    </div>
  );
}
