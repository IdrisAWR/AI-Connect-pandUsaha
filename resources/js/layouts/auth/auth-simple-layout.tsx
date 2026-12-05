import Logo from '@/components/logo';
import Toggles from '@/components/toggles';
import { Link } from '@inertiajs/react';

interface AuthLayoutProps {
    children: React.ReactNode;
    title?: string;
    description?: string;
}

export default function AuthSimpleLayout({ children, title, description }: AuthLayoutProps) {
    return (
        <div className="bg-background flex min-h-svh flex-col items-center justify-center p-4 pt-20 md:p-8 md:pt-20">
            <Toggles className="fixed top-4 right-4" />
            <div className="flex w-full max-w-md flex-col gap-6">
                <Link href={route('home')} className="flex items-center justify-center gap-2 text-lg font-semibold">
                    <Logo className="size-10" />
                    PandUsaha
                </Link>

                <div className="bg-card flex flex-col gap-6 rounded-2xl border p-6 md:p-8">
                    <div className="space-y-2">
                        <h1 className="text-2xl font-semibold">{title}</h1>
                        <p className="text-muted-foreground text-sm">{description}</p>
                    </div>
                    {children}
                </div>
            </div>
        </div>
    );
}
