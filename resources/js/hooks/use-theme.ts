import { useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';

export type Theme = 'dark' | 'light';

const root = () => document.documentElement;

// The <html> class is the single source of truth; app.blade.php sets it before first paint.
const current = (): Theme => (root().classList.contains('light') ? 'light' : 'dark');

function subscribe(onChange: () => void) {
    const observer = new MutationObserver(onChange);
    observer.observe(root(), { attributes: true, attributeFilter: ['class'] });

    return () => observer.disconnect();
}

function apply(theme: Theme) {
    root().classList.toggle('light', theme === 'light');

    try {
        localStorage.setItem('theme', theme);
    } catch {
        // Storage can be blocked; the choice then lasts until reload.
    }
}

export function useTheme() {
    const theme = useSyncExternalStore<Theme>(subscribe, current, () => 'dark');

    /** Switches mode with light rising from the given point, where the browser supports it. */
    const toggle = (x: number, y: number) => {
        const next = theme === 'dark' ? 'light' : 'dark';

        if (!document.startViewTransition || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            return apply(next);
        }

        // Far enough for the soft edge to clear the farthest corner.
        const reach = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) + 160;
        root().style.setProperty('--sun-x', `${x}px`);
        root().style.setProperty('--sun-y', `${y}px`);
        root().style.setProperty('--sun-reach', `${reach}px`);

        const glow = document.createElement('div');
        glow.className = 'sunrise-glow';
        glow.setAttribute('aria-hidden', 'true');

        const transition = document.startViewTransition(() => {
            flushSync(() => apply(next));
            document.body.append(glow);
        });

        transition.finished.finally(() => glow.remove());
    };

    return { theme, toggle };
}
