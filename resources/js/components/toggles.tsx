import LanguageToggle from '@/components/language-toggle';
import ThemeToggle from '@/components/theme-toggle';
import { cn } from '@/lib/utils';

export default function Toggles({ className }: { className?: string }) {
    return (
        <div className={cn('flex shrink-0 items-center gap-2', className)}>
            <LanguageToggle />
            <ThemeToggle />
        </div>
    );
}
