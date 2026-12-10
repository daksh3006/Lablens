"use client";

import { motion, useReducedMotion } from "framer-motion";

/**
 * Calm light-mode Aurora ambient layer inspired by React Bits Aurora.
 * Uses soft eucalyptus/mint/mist gradients with ultra-slow drift.
 */
export function AuroraBackdrop() {
  const prefersReduced = useReducedMotion();

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 -z-10 overflow-hidden"
    >
      <motion.div
        animate={
          prefersReduced
            ? undefined
            : {
                x: [0, 36, -24, 0],
                y: [0, 20, -16, 0],
                scale: [1, 1.06, 0.98, 1],
              }
        }
        transition={{
          duration: 24,
          repeat: Infinity,
          ease: "easeInOut",
        }}
        className="absolute -left-24 -top-28 h-[34rem] w-[46rem] rounded-full bg-gradient-to-br from-[#BFE5D5]/45 via-[#D9EFE6]/35 to-transparent blur-3xl"
      />

      <motion.div
        animate={
          prefersReduced
            ? undefined
            : {
                x: [0, -32, 22, 0],
                y: [0, -18, 24, 0],
                scale: [1, 0.96, 1.05, 1],
              }
        }
        transition={{
          duration: 28,
          repeat: Infinity,
          ease: "easeInOut",
        }}
        className="absolute -right-24 top-10 h-[30rem] w-[42rem] rounded-full bg-gradient-to-bl from-[#D4E6F8]/40 via-[#E7F2EC]/30 to-transparent blur-3xl"
      />

      <motion.div
        animate={
          prefersReduced
            ? undefined
            : {
                x: [0, 20, -20, 0],
                y: [0, -14, 12, 0],
              }
        }
        transition={{
          duration: 32,
          repeat: Infinity,
          ease: "easeInOut",
        }}
        className="absolute bottom-[-12rem] left-1/3 h-[26rem] w-[40rem] rounded-full bg-gradient-to-tr from-[#F4E4D4]/35 via-[#E5F1EA]/30 to-transparent blur-3xl"
      />
    </div>
  );
}
