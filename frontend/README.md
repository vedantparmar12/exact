# fs-explorer Modern UI

Modern Next.js frontend for fs-explorer built with shadcn/ui components.

## Design System

Based on shadcn preset with the following specifications:

- **Base**: Radix UI
- **Style**: Lyra
- **Color Scheme**: Gray base with Amber theme
- **Font**: JetBrains Mono
- **Icon Library**: Hugeicons
- **Border Radius**: None (sharp corners for brutalist aesthetic)
- **Menu Style**: Bold accents

## Tech Stack

- **Framework**: Next.js 15+ (App Router)
- **UI Components**: shadcn/ui
- **Styling**: Tailwind CSS 4
- **TypeScript**: Full type safety
- **Real-time**: WebSocket for live updates

## Getting Started

### Prerequisites

- Node.js 18+ installed
- FastAPI backend running on `localhost:8000`

### Installation

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Open http://localhost:3000
```

### Production Build

```bash
# Build for production
npm run build

# Start production server
npm start
```

## Project Structure

```
frontend/
├── app/
│   ├── globals.css          # Tailwind & theme styles
│   ├── layout.tsx           # Root layout with font config
│   └── page.tsx             # Main application page
├── components/
│   └── ui/                  # shadcn components
│       ├── button.tsx
│       ├── card.tsx
│       ├── input.tsx
│       └── badge.tsx
├── lib/
│   └── utils.ts             # Utility functions (cn helper)
├── next.config.ts           # Next.js configuration
├── tailwind.config.ts       # Tailwind configuration
└── tsconfig.json            # TypeScript configuration
