import { useTheme } from '@/hooks/use-theme';
import { useEffect, useRef } from 'react';

/** Vanta NET behind the hero. Skipped for reduced motion; without WebGL the plain background stays. */
export default function NetBackground() {
    const ref = useRef<HTMLDivElement>(null);
    const { theme } = useTheme();

    useEffect(() => {
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

        let effect: { destroy: () => void } | undefined;
        let gone = false;

        // Loaded after the page so three.js does not delay the first paint.
        Promise.all([import('three'), import('vanta/dist/vanta.net.min')])
            .then(([THREE, { default: NET }]) => {
                if (gone) return;

                effect = NET({
                    el: ref.current,
                    THREE,
                    color: theme === 'light' ? 0xbf730f : 0xeaa11b,
                    backgroundColor: theme === 'light' ? 0xfaf7f0 : 0x080d1c,
                    points: window.innerWidth < 768 ? 6 : 9,
                    maxDistance: 21,
                    spacing: 18,
                    mouseControls: true,
                    touchControls: true,
                    gyroControls: false,
                });
            })
            .catch(console.warn);

        return () => {
            gone = true;
            effect?.destroy();
        };
    }, [theme]);

    // The fade keeps the lines faint behind the text and blends into the next section.
    return (
        <div aria-hidden="true" className="absolute inset-0">
            <div ref={ref} className="size-full opacity-50" />
            <div className="from-background pointer-events-none absolute inset-x-0 bottom-0 h-32 bg-linear-to-t to-transparent" />
        </div>
    );
}
