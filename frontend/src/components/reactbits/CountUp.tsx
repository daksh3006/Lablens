"use client";

import { useEffect, useState } from "react";
import { useMotionValue, useSpring, useReducedMotion } from "framer-motion";

interface CountUpProps {
  to: number;
  decimals?: number;
  className?: string;
}

/**
 * Smooth spring-animated numeric counter inspired by React Bits CountUp.
 */
export function CountUp({ to, decimals = 0, className = "" }: CountUpProps) {
  const prefersReduced = useReducedMotion();
  const motionVal = useMotionValue(0);
  const spring = useSpring(motionVal, { stiffness: 120, damping: 20 });
  const [display, setDisplay] = useState(() =>
    prefersReduced ? to.toFixed(decimals) : (0).toFixed(decimals)
  );

  useEffect(() => {
    if (prefersReduced) {
      setDisplay(to.toFixed(decimals));
      return;
    }
    motionVal.set(to);
    const unsub = spring.on("change", (latest) => {
      setDisplay(latest.toFixed(decimals));
    });
    return () => unsub();
  }, [to, decimals, prefersReduced, motionVal, spring]);

  return <span className={className}>{display}</span>;
}
