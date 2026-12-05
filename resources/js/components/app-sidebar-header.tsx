import Toggles from '@/components/toggles';
import { SidebarTrigger } from '@/components/ui/sidebar';

export function AppSidebarHeader({ title, actions }: { title: string; actions?: React.ReactNode }) {
    return (
        <header className="bg-background sticky top-0 z-10 flex h-16 shrink-0 items-center gap-2 border-b px-4">
            <SidebarTrigger />
            <span className="min-w-0 flex-1 truncate text-sm font-medium">{title}</span>
            {actions}
            <Toggles />
        </header>
    );
}
