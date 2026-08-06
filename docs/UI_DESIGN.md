# NeuraDesk — UI Design System

## Design Tokens

### Colors
```css
--primary: #4F46E5;      /* Indigo — CTAs, links, focus rings */
--secondary: #7C3AED;    /* Violet — accents, gradients */
--accent: #06B6D4;       /* Cyan — highlights, badges */
--background: #09090B;     /* Zinc-950 — page background */
--card: #18181B;           /* Zinc-900 — card surfaces */
--text: #F8FAFC;           /* Slate-50 — primary text */
--muted: #A1A1AA;          /* Zinc-400 — secondary text */
--success: #22C55E;
--warning: #F59E0B;
--danger: #EF4444;
--border: rgba(255,255,255,0.08);
--glass: rgba(24,24,27,0.7);
```

### Typography
- **Display:** Inter / Geist Sans — 700 weight
- **Body:** Inter — 400/500 weight
- **Mono:** JetBrains Mono — code, citations
- **Scale:** 12 / 14 / 16 / 18 / 24 / 30 / 36 / 48px

### Spacing
Base unit: 4px. Scale: 4, 8, 12, 16, 24, 32, 48, 64, 96

### Border Radius
- sm: 6px (inputs, badges)
- md: 10px (buttons, cards)
- lg: 16px (modals, panels)
- xl: 24px (hero sections)
- full: 9999px (avatars, pills)

### Shadows
```css
--shadow-sm: 0 1px 2px rgba(0,0,0,0.3);
--shadow-md: 0 4px 12px rgba(0,0,0,0.4);
--shadow-lg: 0 8px 32px rgba(0,0,0,0.5);
--shadow-glow: 0 0 40px rgba(79,70,229,0.15);
```

## Glassmorphism Pattern
```css
.glass {
  background: rgba(24, 24, 27, 0.7);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.08);
}
```

## Page Layouts

### Landing Page
```
┌─────────────────────────────────────────────┐
│  Nav: Logo | Features | Pricing | Login     │
├─────────────────────────────────────────────┤
│                                             │
│     Hero: Headline + Subtitle + CTA         │
│     Animated gradient background            │
│     Product screenshot/mockup               │
│                                             │
├─────────────────────────────────────────────┤
│  Features Grid (3x2) with icons             │
├─────────────────────────────────────────────┤
│  How It Works (3 steps)                     │
├─────────────────────────────────────────────┤
│  Testimonials / Social Proof                │
├─────────────────────────────────────────────┤
│  CTA Section + Footer                       │
└─────────────────────────────────────────────┘
```

### Dashboard Layout
```
┌──────┬──────────────────────────────────────┐
│      │  Top Bar: Search | Notifications |   │
│ Side │  Profile                              │
│ bar  ├──────────────────────────────────────┤
│      │                                      │
│ Nav  │  Main Content Area                   │
│      │                                      │
│      │                                      │
└──────┴──────────────────────────────────────┘
```

### Chat Interface
```
┌─────────────────────────────────────────────┐
│  Chat Header: Title | Model | Actions       │
├─────────────────────────────────────────────┤
│                                             │
│  Messages (scrollable)                      │
│  ┌─ User bubble (right, primary)           │
│  └─ Assistant bubble (left, card)           │
│     └─ Citations panel                      │
│     └─ Confidence badge                     │
│                                             │
├─────────────────────────────────────────────┤
│  Input: Textarea + Attach + Send            │
│  Suggested prompts chips                    │
└─────────────────────────────────────────────┘
```

## Component Library

### Core Components (shadcn/ui extended)
- Button (primary, secondary, ghost, destructive)
- Input, Textarea, Select
- Card (glass variant)
- Dialog, Sheet, Popover
- Tabs, Accordion
- Avatar, Badge
- Skeleton loaders
- Toast notifications
- Data tables with sorting/filtering
- Charts (recharts)

### Custom Components
- `GlassCard` — glassmorphism container
- `ChatMessage` — message with citations
- `DocumentCard` — file preview card
- `UploadZone` — drag-and-drop upload
- `SearchCommand` — Cmd+K global search
- `SidebarNav` — collapsible sidebar
- `StatCard` — analytics metric card
- `EmptyState` — illustrated empty states
- `ConfidenceBadge` — AI confidence indicator
- `CitationPanel` — source references
- `ActivityFeed` — recent activity timeline

## Animations (Framer Motion)

| Element | Animation |
|---------|-----------|
| Page transitions | Fade + slide up (200ms) |
| Cards on hover | Scale 1.02 + shadow lift |
| Sidebar collapse | Width spring animation |
| Chat messages | Stagger fade-in |
| Loading skeletons | Pulse shimmer |
| Toast | Slide from top-right |
| Modal | Scale + fade backdrop |
| Upload progress | Width fill animation |

## Responsive Breakpoints
- sm: 640px
- md: 768px
- lg: 1024px
- xl: 1280px
- 2xl: 1536px

Mobile: Bottom nav, collapsible sidebar as sheet
Tablet: Icon-only sidebar
Desktop: Full sidebar + content

## Accessibility
- Focus visible rings (primary color)
- ARIA labels on all interactive elements
- Keyboard navigation (Tab, Escape, Enter)
- Screen reader announcements for toasts
- Color contrast ratio ≥ 4.5:1
- Reduced motion media query support

## Dark Mode
Dark mode is the default. Light mode available via settings toggle.
All components designed dark-first with light mode as override.
