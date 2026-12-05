import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import 'lenis/dist/lenis.css';
import { useEffect } from 'react';

/** Smooth scrolling for the current page, driven by GSAP's ticker so ScrollTrigger stays in step. */
export function useSmoothScroll() {
    useEffect(() => {
        const media = gsap.matchMedia();

        media.add('(prefers-reduced-motion: no-preference)', () => {
            const lenis = new Lenis();
            const raf = (seconds: number) => lenis.raf(seconds * 1000);

            lenis.on('scroll', ScrollTrigger.update);
            gsap.ticker.add(raf);
            gsap.ticker.lagSmoothing(0);

            return () => {
                gsap.ticker.remove(raf);
                gsap.ticker.lagSmoothing(500, 33);
                lenis.destroy();
            };
        });

        return () => media.revert();
    }, []);
}
