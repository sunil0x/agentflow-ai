import {
  Briefcase,
  ClipboardCheck,
  Cpu,
  History,
  Inbox,
  LayoutDashboard,
  Mail,
  ShieldAlert,
  SlidersHorizontal,
  Tag,
  User,
} from 'lucide-react'

export const CATEGORIES = ['work', 'personal', 'promotional', 'spam']
export const PRIORITIES = ['high', 'medium', 'low']
export const PROVIDERS = ['ollama', 'gemini', 'groq']

// `filter` goes to GET /emails, `count` is a field of GET /emails/counts.
export const FOLDERS = [
  { path: 'inbox', title: 'Inbox', icon: Inbox, filter: {}, count: 'total' },
  { path: 'work', title: 'Work', icon: Briefcase, filter: { category: 'work' }, count: 'work' },
  {
    path: 'personal',
    title: 'Personal',
    icon: User,
    filter: { category: 'personal' },
    count: 'personal',
  },
  {
    path: 'promotional',
    title: 'Promotional',
    icon: Tag,
    filter: { category: 'promotional' },
    count: 'promotional',
  },
  { path: 'spam', title: 'Spam', icon: ShieldAlert, filter: { category: 'spam' }, count: 'spam' },
  {
    path: 'review',
    title: 'Review Queue',
    icon: ClipboardCheck,
    filter: { review_status: 'need_review' },
    count: 'need_review',
  },
]

export const NAVIGATION = [
  {
    label: 'Workspace',
    items: [{ path: 'overview', title: 'Overview', icon: LayoutDashboard }, ...FOLDERS],
  },
  {
    label: 'Analytics',
    items: [{ path: 'history', title: 'Classification History', icon: History }],
  },
  {
    label: 'Settings',
    items: [
      { path: 'settings/providers', title: 'AI Providers', icon: Cpu },
      { path: 'settings/gmail', title: 'Gmail Integration', icon: Mail },
      { path: 'settings/preferences', title: 'Preferences', icon: SlidersHorizontal },
    ],
  },
]
