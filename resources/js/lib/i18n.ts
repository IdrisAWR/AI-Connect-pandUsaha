import jv from '../../../lang/jv.json';

export type Locale = 'id' | 'jv';

// The server renders <html lang> from the `locale` cookie, and the same dictionary serves both sides.
export const locale = (): Locale => (document.documentElement.lang === 'jv' ? 'jv' : 'id');

/** Indonesian text is the key; anything without a translation stays Indonesian. */
export function t(text: string, params: Record<string, string | number> = {}): string {
    const translated = locale() === 'jv' ? ((jv as Record<string, string>)[text] ?? text) : text;

    return Object.entries(params).reduce((result, [key, value]) => result.replace(`:${key}`, String(value)), translated);
}
