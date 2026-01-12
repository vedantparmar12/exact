# Quick Start Guide - StatsAI SaaS Platform

## 🚀 Get Running in 2 Minutes

### Step 1: Start the Backend (Terminal 1)

```bash
cd C:\Users\vedan\Desktop\agentic-file-search
uv run uvicorn fs_explorer.server:app --host 127.0.0.1 --port 8000
```

**Expected Output**:
```
INFO:     Started server process
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Start the Frontend (Terminal 2)

```bash
cd C:\Users\vedan\Desktop\agentic-file-search\frontend
npm run dev
```

**Expected Output**:
```
  ▲ Next.js 16.1.1
  - Local:        http://localhost:3000
  ✓ Starting...
  ✓ Ready in 2.5s
```

### Step 3: Open Your Browser

Navigate to: **http://localhost:3000**

---

## 🎯 What to Test

### 1. Landing Page (`/`)
- ✅ See the animated UnicornStudio background
- ✅ Scroll down to see navbar glassmorphism effect
- ✅ Watch the infinite marquee testimonials
- ✅ View the features grid
- ✅ Click "Try it out" to go to dashboard

### 2. Pricing Page (`/pricing`)
- URL: `http://localhost:3000/pricing`
- ✅ See 3 pricing tiers
- ✅ Notice the "Most Popular" badge
- ✅ Scroll through FAQ section

### 3. Authentication Pages
- **Login**: `http://localhost:3000/login`
  - ✅ Enter any email/password
  - ✅ Click "Sign In" → redirects to dashboard

- **Signup**: `http://localhost:3000/signup`
  - ✅ Fill in the form
  - ✅ Click "Create Account" → redirects to dashboard

### 4. Dashboard (`/app`)
- URL: `http://localhost:3000/app`
- ✅ Enter folder: `data/test_acquisition`
- ✅ Enter query: "What is the purchase price?"
- ✅ Click "Execute"
- ✅ Watch real-time execution log
- ✅ See the response with citations
- ✅ View token usage stats

---

## 📱 Mobile Testing

1. Open DevTools (F12)
2. Click the device toggle (Ctrl+Shift+M)
3. Select "iPhone SE" or resize to 375px
4. Test:
   - ✅ Hamburger menu works
   - ✅ All pages are readable
   - ✅ Forms are usable

---

## 🎨 Key Features to Notice

### Glassmorphism Navbar
- Starts transparent
- Becomes blurred with background on scroll
- Smooth 300ms transition

### Infinite Marquee
- Top row moves LEFT
- Bottom row moves RIGHT
- 20 testimonial cards total
- 60-second smooth loop

### UnicornStudio Hero
- Interactive animated background
- Project ID: `YPlMEyPmhY6DktQEJMyB`
- 100vh height
- Gradient overlay for text readability

### Color-Coded Steps
- 🔵 Blue = scan_folder
- 🟣 Purple = preview_file
- 🟢 Green = parse_file
- 🟠 Amber = grep/glob

---

## 🐛 Troubleshooting

### Frontend won't start?
```bash
cd frontend
npm install
npm run dev
```

### Backend error?
```bash
# Check if you have a .env file with GOOGLE_API_KEY
cd C:\Users\vedan\Desktop\agentic-file-search
cat .env
```

### Port 3000 already in use?
```bash
# Kill the process or use a different port
npm run dev -- -p 3001
```

### Port 8000 already in use?
```bash
# Change the port
uvicorn fs_explorer.server:app --host 127.0.0.1 --port 8001
```

---

## 📂 Quick File Reference

### Main Pages
- Landing: `frontend/app/page.tsx`
- Dashboard: `frontend/app/app/page.tsx`
- Pricing: `frontend/app/pricing/page.tsx`
- Login: `frontend/app/login/page.tsx`
- Signup: `frontend/app/signup/page.tsx`

### Components
- Navbar: `frontend/components/landing/navbar.tsx`
- Testimonials: `frontend/components/landing/testimonial-marquee.tsx`
- Features: `frontend/components/landing/features-section.tsx`

### Styling
- Global CSS: `frontend/app/globals.css`
- Tailwind Config: `frontend/tailwind.config.ts`
- Colors: Amber theme defined in globals.css

---

## ⚡ Production Build

### Test the production build:
```bash
cd frontend
npm run build
npm start
```

**Expected**: All pages build successfully with no errors.

---

## ✅ Verification Checklist

After starting both servers, verify:

- [ ] Landing page loads at `localhost:3000`
- [ ] UnicornStudio background animates
- [ ] Navbar changes on scroll
- [ ] Testimonials marquee animates
- [ ] All navigation links work
- [ ] Pricing page displays 3 tiers
- [ ] Login form redirects to dashboard
- [ ] Signup form redirects to dashboard
- [ ] Dashboard executes queries
- [ ] WebSocket connection works
- [ ] Real-time updates appear
- [ ] No console errors
- [ ] Mobile view works

---

## 🎉 Success Indicators

You'll know it's working when:

1. **Landing page** shows animated background with "INTELLIGENT ANALYTICS, FINALLY."
2. **Testimonials** scroll smoothly in opposite directions
3. **Dashboard** shows real-time execution log as query runs
4. **No errors** in browser console (F12)
5. **Both servers** running without crashes

---

## 📞 Need Help?

Check these files:
- **Testing Report**: `TESTING_REPORT.md` (detailed test results)
- **SaaS Transformation**: `SAAS_TRANSFORMATION.md` (complete overview)
- **UI Implementation**: `UI_IMPLEMENTATION.md` (original UI details)
- **README**: `README.md` (project overview)

---

**Estimated Time**: 2-5 minutes to start, 10 minutes to test everything

**Status**: ✅ Ready to launch!
