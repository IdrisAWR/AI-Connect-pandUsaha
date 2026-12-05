import { AppContent } from '@/components/app-content';
import { AppShell } from '@/components/app-shell';
import { AppSidebar } from '@/components/app-sidebar';
import { AppSidebarHeader } from '@/components/app-sidebar-header';

export interface AppLayoutProps {
    children: React.ReactNode;
    title: string;
    actions?: React.ReactNode;
}

export default function AppSidebarLayout({ children, title, actions }: AppLayoutProps) {
    return (
        <AppShell variant="sidebar">
            <AppSidebar />
            <AppContent variant="sidebar">
                <AppSidebarHeader title={title} actions={actions} />
                <div className="flex flex-1 flex-col">{children}</div>
            </AppContent>
        </AppShell>
    );
}
