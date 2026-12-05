import { t } from '@/lib/i18n';
import { type Source } from '@/types';
import { ExternalLink } from 'lucide-react';

export default function SourceList({ sources, date }: { sources: Source[]; date: string }) {
    return (
        <div className="space-y-2">
            <ul className="space-y-2">
                {sources.map((source) => (
                    <li key={source.url}>
                        <a
                            href={source.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-primary inline-flex items-center gap-2 text-sm font-medium underline underline-offset-4"
                        >
                            {t(source.title)}
                            <ExternalLink className="size-4" strokeWidth={1.5} />
                        </a>
                    </li>
                ))}
            </ul>
            <p className="text-muted-foreground text-xs">{t('Daftar sumber disusun :date', { date })}</p>
        </div>
    );
}
