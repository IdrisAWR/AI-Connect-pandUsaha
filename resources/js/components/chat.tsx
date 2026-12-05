import Logo from '@/components/logo';
import { Button } from '@/components/ui/button';
import VoiceButton from '@/components/voice-button';
import { t } from '@/lib/i18n';
import { linkify } from '@/lib/linkify';
import { cn } from '@/lib/utils';
import { type Greeting, type Message, type SharedData } from '@/types';
import { router, usePage } from '@inertiajs/react';
import { ArrowUp, LoaderCircle } from 'lucide-react';
import { FormEvent, ReactNode, useEffect, useRef, useState } from 'react';

/** The service greets "Juragan" with emoji; show the signed-in name instead, or no name for guests. */
const personalize = (text: string, name?: string) =>
    text
        .replace(/\p{Extended_Pictographic}️?\s*/gu, '')
        .replace(/,\s*Juragan/g, () => (name ? `, ${name}` : ''))
        .trim();

interface ChatProps {
    messages: Message[];
    greeting?: Greeting;
    /** Where new messages and retries are posted. */
    url: string;
    error?: string;
    /** Called instead of sending when the guest quota is used up. */
    onBlocked?: () => void;
    /** Rendered after the conversation. */
    children?: ReactNode;
    footer?: ReactNode;
}

export default function Chat({ messages, greeting, url, error, onBlocked, children, footer }: ChatProps) {
    const [text, setText] = useState('');
    const [pending, setPending] = useState<string | null>(null);
    const [busy, setBusy] = useState(false);
    const [voiceError, setVoiceError] = useState('');
    const name = usePage<SharedData>().props.auth.user?.name;
    const bottom = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (messages.length || busy) bottom.current?.scrollIntoView({ block: 'end' });
    }, [messages.length, busy]);

    const post = (value: string | null) => {
        if (busy) return;
        if (value !== null && onBlocked) return onBlocked();

        router.post(url, value === null ? {} : { text: value }, {
            preserveScroll: true,
            preserveState: true,
            onStart: () => {
                setBusy(true);
                setPending(value);
                setText('');
            },
            // A validation error means the message was not stored, so give it back.
            onError: (errors) => !errors.ai && value && setText(value),
            onFinish: () => {
                setBusy(false);
                setPending(null);
            },
        });
    };

    const submit = (e: FormEvent) => {
        e.preventDefault();
        if (text.trim()) post(text);
    };

    // Hide the optimistic bubble once the server copy has arrived.
    const showPending = pending !== null && messages.at(-1)?.text !== pending;
    const awaitingReply = messages.at(-1)?.role === 'user';
    const chips = !busy && messages.at(-1)?.role === 'pandu' ? (messages.at(-1)?.chips ?? []) : [];

    return (
        <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col px-4">
            <div className="flex flex-1 flex-col gap-6 py-6" aria-live="polite">
                {messages.length === 0 && pending === null && (
                    <div className="flex flex-1 flex-col items-center justify-center gap-6 text-center">
                        <Logo className="size-24" />
                        <h1 className="max-w-xl font-serif text-xl leading-relaxed font-semibold md:text-2xl">
                            {greeting && personalize(t(greeting.text), name)}
                        </h1>
                        <div className="grid w-full max-w-xl gap-2 sm:grid-cols-2">
                            {greeting?.chips.map((chip) => (
                                <button
                                    key={chip}
                                    type="button"
                                    onClick={() => post(t(chip))}
                                    className="bg-card hover:border-primary rounded-xl border p-4 text-left text-sm transition-colors"
                                >
                                    {t(chip)}
                                </button>
                            ))}
                        </div>
                    </div>
                )}

                {messages.map((message, i) => (
                    <Bubble key={i} message={message} />
                ))}
                {showPending && <Bubble message={{ role: 'user', text: pending }} />}

                {chips.length > 0 && (
                    <div className="flex flex-wrap gap-2 pl-11">
                        {chips.map((chip) => (
                            <Button
                                key={chip}
                                variant="outline"
                                size="sm"
                                className="h-auto min-h-9 py-2 whitespace-normal"
                                onClick={() => post(chip)}
                            >
                                {chip}
                            </Button>
                        ))}
                    </div>
                )}

                {busy && (
                    <p className="text-muted-foreground flex items-center gap-2 text-sm">
                        <LoaderCircle className="size-4 animate-spin" />
                        {t('Pandu sedang menyiapkan jawaban...')}
                    </p>
                )}

                {error && (
                    <p role="alert" className="text-destructive text-sm">
                        {error}
                    </p>
                )}
                {awaitingReply && !busy && (
                    <Button variant="outline" size="sm" className="self-start" onClick={() => post(null)}>
                        {t('Coba minta jawaban lagi')}
                    </Button>
                )}

                {children}
                <div ref={bottom} />
            </div>

            <div className="bg-background sticky bottom-0 space-y-2 pt-2 pb-4">
                {voiceError && (
                    <p role="alert" className="text-destructive text-center text-sm">
                        {voiceError}
                    </p>
                )}
                <form onSubmit={submit} className="bg-card border-input focus-within:border-primary flex items-end gap-2 rounded-2xl border p-2">
                    <label htmlFor="composer" className="sr-only">
                        {t('Pesan untuk Pandu')}
                    </label>
                    <textarea
                        id="composer"
                        rows={2}
                        maxLength={1000}
                        value={text}
                        onChange={(e) => setText(e.target.value)}
                        onKeyDown={(e) => {
                            if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                                e.preventDefault();
                                e.currentTarget.form?.requestSubmit();
                            }
                        }}
                        placeholder={t('Ceritakan kendala usahamu...')}
                        className="flex-1 resize-none bg-transparent px-2 py-1 text-base outline-hidden md:text-sm"
                    />
                    <VoiceButton onText={(heard) => setText((typed) => `${typed} ${heard}`.trim().slice(0, 1000))} onError={setVoiceError} />
                    <Button type="submit" size="icon" aria-label={t('Kirim')} disabled={busy || !text.trim()}>
                        <ArrowUp strokeWidth={2} />
                    </Button>
                </form>
                {footer && <div className="text-muted-foreground text-center text-xs leading-relaxed">{footer}</div>}
            </div>
        </div>
    );
}

function Bubble({ message }: { message: Message }) {
    const user = message.role === 'user';

    return (
        <div className={cn('flex gap-3', user && 'justify-end')}>
            {!user && <Logo className="mt-1 size-8 shrink-0" />}
            <div
                className={cn('min-w-0 text-sm leading-relaxed break-words', user ? 'bg-secondary max-w-[85%] rounded-2xl px-4 py-3' : 'flex-1 py-2')}
            >
                <p className="whitespace-pre-line">
                    <span className="sr-only">{user ? t('Kamu: ') : 'Pandu: '}</span>
                    {user ? message.text : <Linked text={message.text} />}
                </p>
                {message.source && (
                    <p className="text-muted-foreground mt-2 text-xs">
                        {t('Sumber')}: <Linked text={message.source} />
                    </p>
                )}
            </div>
        </div>
    );
}

function Linked({ text }: { text: string }) {
    return linkify(text).map((part, i) =>
        part.href ? (
            <a
                key={i}
                href={part.href}
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary font-medium break-all underline underline-offset-4"
            >
                {part.text}
            </a>
        ) : (
            part.text
        ),
    );
}
