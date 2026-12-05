import { LucideIcon } from 'lucide-react';

export interface Auth {
    user: User;
}

export interface BreadcrumbItem {
    title: string;
    href: string;
}

export interface NavGroup {
    title: string;
    items: NavItem[];
}

export interface NavItem {
    title: string;
    url: string;
    icon?: LucideIcon | null;
    isActive?: boolean;
}

export interface SharedData {
    name: string;
    quote: { message: string; author: string };
    auth: Auth;
    [key: string]: unknown;
}

export interface User {
    id: number;
    name: string;
    email: string;
    business_name: string | null;
    avatar?: string;
    email_verified_at: string | null;
    created_at: string;
    updated_at: string;
    [key: string]: unknown; // This allows for additional properties...
}

export interface Summary {
    understanding: string;
    needs: string[];
    steps: string[];
    documents: string[];
}

export interface Message {
    role: 'user' | 'pandu';
    text: string;
    source?: string;
    chips?: string[];
}

export interface Consultation {
    id: number;
    title: string;
    messages: Message[];
    summary: Summary | null;
}

export interface Greeting {
    text: string;
    chips: string[];
}
