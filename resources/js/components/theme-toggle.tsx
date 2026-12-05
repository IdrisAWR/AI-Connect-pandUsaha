import { useTheme } from '@/hooks/use-theme';
import { t } from '@/lib/i18n';
import { cn } from '@/lib/utils';
import { Moon, Sun } from 'lucide-react';

export default function ThemeToggle({ className }: { className?: string }) {
    const { theme, toggle } = useTheme();
    const light = theme === 'light';
    const icon = 'absolute size-5 transition-[transform,opacity] duration-500 ease-out motion-reduce:transition-none';

    return (
        <button
            type="button"
            onClick={(e) => {
                const box = e.currentTarget.getBoundingClientRect();
                toggle(box.left + box.width / 2, box.top + box.height / 2);
            }}
            aria-label={light ? t('Ganti ke mode gelap') : t('Ganti ke mode terang')}
            title={light ? t('Mode gelap') : t('Mode terang')}
            className={cn(
                'bg-card text-foreground hover:border-gold focus-visible:ring-ring relative flex size-10 shrink-0 items-center justify-center overflow-hidden rounded-full border transition-colors focus-visible:ring-2 focus-visible:outline-hidden',
                className,
            )}
        >
            {/* The sun rises and sets; the moon takes its place. */}
            <Sun
                className={cn(icon, 'text-gold', light ? 'translate-y-0 rotate-0 opacity-100' : 'translate-y-8 -rotate-90 opacity-0')}
                strokeWidth={1.75}
            />
            <Moon className={cn(icon, light ? '-translate-y-8 rotate-90 opacity-0' : 'translate-y-0 rotate-0 opacity-100')} strokeWidth={1.75} />
        </button>
    );
}
