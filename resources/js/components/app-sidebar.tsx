import { NavUser } from '@/components/nav-user';
import {
    Sidebar,
    SidebarContent,
    SidebarFooter,
    SidebarGroup,
    SidebarGroupLabel,
    SidebarHeader,
    SidebarMenu,
    SidebarMenuButton,
    SidebarMenuItem,
} from '@/components/ui/sidebar';
import { t } from '@/lib/i18n';
import { type SharedData } from '@/types';
import { Link, usePage } from '@inertiajs/react';
import { FileCheck2, ReceiptText, SquarePen } from 'lucide-react';
import AppLogo from './app-logo';

const guides = [
    { title: 'Panduan Perizinan', url: '/panduan/perizinan', icon: FileCheck2 },
    { title: 'Panduan Pajak', url: '/panduan/pajak', icon: ReceiptText },
];

export function AppSidebar() {
    const page = usePage<SharedData>();
    const history = page.props.history as { id: number; title: string }[];

    const item = (url: string, title: string, Icon?: typeof SquarePen) => (
        <SidebarMenuItem key={url}>
            <SidebarMenuButton asChild isActive={page.url === url}>
                <Link href={url}>
                    {Icon && <Icon strokeWidth={1.5} />}
                    <span className="truncate">{title}</span>
                </Link>
            </SidebarMenuButton>
        </SidebarMenuItem>
    );

    return (
        <Sidebar collapsible="offcanvas">
            <SidebarHeader>
                <SidebarMenu className="gap-1">
                    <SidebarMenuItem>
                        <SidebarMenuButton size="lg" asChild>
                            <Link href="/dashboard">
                                <AppLogo />
                            </Link>
                        </SidebarMenuButton>
                    </SidebarMenuItem>
                    {item('/dashboard', t('Chat baru'), SquarePen)}
                    {guides.map((guide) => item(guide.url, t(guide.title), guide.icon))}
                </SidebarMenu>
            </SidebarHeader>

            <SidebarContent>
                {history.length > 0 && (
                    <SidebarGroup>
                        <SidebarGroupLabel>{t('Riwayat')}</SidebarGroupLabel>
                        <SidebarMenu className="gap-1">{history.map((chat) => item(`/konsultasi/${chat.id}`, chat.title))}</SidebarMenu>
                    </SidebarGroup>
                )}
            </SidebarContent>

            <SidebarFooter>
                <NavUser />
            </SidebarFooter>
        </Sidebar>
    );
}
