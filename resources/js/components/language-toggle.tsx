import { locale } from '@/lib/i18n';
import { router } from '@inertiajs/react';
import { Languages } from 'lucide-react';

export default function LanguageToggle() {
    const javanese = locale() === 'jv';

    const toggle = () => {
        const next = javanese ? 'id' : 'jv';
        document.cookie = `locale=${next}; path=/; max-age=31536000; samesite=lax`;
        document.documentElement.lang = next;
        // Re-fetches the page so server text follows too.
        router.reload();
    };

    return (
        <button
            type="button"
            onClick={toggle}
            aria-label={javanese ? 'Ganti menyang basa Indonesia' : 'Ganti ke Bahasa Jawa'}
            title={javanese ? 'Bahasa Indonesia' : 'Basa Jawa'}
            className="bg-card text-foreground hover:border-gold focus-visible:ring-ring flex h-10 shrink-0 items-center gap-1 rounded-full border px-3 text-xs font-semibold transition-colors focus-visible:ring-2 focus-visible:outline-hidden"
        >
            <Languages className="text-gold size-4" strokeWidth={1.75} />
            {javanese ? 'JW' : 'ID'}
        </button>
    );
}
