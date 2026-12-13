# Free Online Play Setup (India <-> UK)

Play Cricket 07 online with a friend for free. Everything below uses
free tiers — no credit card needed anywhere except Cloudflare (which
won't charge you on the free plan).

## What you both need

- **Cricket 07 (PC)** installed, with an unprotected .exe (no SafeDisc).
- A browser with **WebGPU**: Chrome 113+, Edge 113+, or Safari 18+.

---

## Step 1 — Build the game (once, on your machine)

The build translates Cricket07.exe → C → WebAssembly. It runs in WSL
(Windows Subsystem for Linux), which is free and built into Windows 11.

### 1a. Install WSL and dependencies

Open PowerShell as Admin:

```powershell
wsl --install
```

Restart, then open the Ubuntu terminal and run:

```bash
# System packages
sudo apt update && sudo apt install -y python3 python3-pip openjdk-21-jdk wget unzip

# Python packages for the translator
pip3 install capstone pefile

# Ghidra 12 (free reverse-engineering tool from the NSA)
cd ~
wget https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_11.3.2_build/ghidra_11.3.2_PUBLIC_20250415.zip
unzip ghidra_11.3.2_PUBLIC_20250415.zip
export GHIDRA=~/ghidra_11.3.2_PUBLIC

# Emscripten (compiles C to WebAssembly)
cd ~
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh
```

### 1b. Copy your game files into WSL

```bash
# From inside WSL, your Windows drives are at /mnt/c/, /mnt/d/, etc.
# Copy your Cricket 07 folder somewhere in WSL:
cp -r "/mnt/c/Program Files (x86)/EA SPORTS/EA SPORTS Cricket 07" ~/cricket07game
```

### 1c. Clone and build

```bash
cd ~
git clone https://github.com/Dhaiwat10/cricket07-browser.git
cd cricket07-browser

# Export function list from your .exe (10-20 minutes first time)
mkdir -p work
GHIDRA=~/ghidra_11.3.2_PUBLIC ghidra/export.sh ~/cricket07game/Cricket07.exe work/functions.json

# Translate x86 to C (the Python translator — takes a few minutes)
python3 -I translator/x86toc.py ~/cricket07game/Cricket07.exe work/functions.json out_all \
    --all --per-file 300 --patches profiles/cricket07.patches.json

# Build the WebAssembly version
source ~/emsdk/emsdk_env.sh
PROFILE=profiles/cricket07.h ./build_web.sh

# Package the site (page + WASM, no game files)
web/make_site.sh site
```

The `site/` folder (~30 MB) is your deployable build.

---

## Step 2 — Deploy the room server (5 minutes, free)

The room server lets players find each other. Cloudflare Workers free
tier gives you 100,000 requests/day — enough for thousands of matches.

### 2a. Create a Cloudflare account

Go to https://dash.cloudflare.com/sign-up — free, no credit card.

### 2b. Install Wrangler and deploy

```bash
# In WSL (or Windows with Node.js installed):
npm install -g wrangler
wrangler login          # opens browser to authorize

cd ~/cricket07-browser/server
npx wrangler deploy

# Set the secret (type any random string when prompted):
npx wrangler secret put NETPLAY_SECRET
```

Note the URL it prints: `https://cricket07-netplay.<you>.workers.dev`

### 2c. TURN relay (optional, free)

Skip this — it's not required. The room server relays inputs through
its WebSocket. Direct WebRTC is just an optimization. If you have
trouble connecting, come back and set up Cloudflare TURN (also free
tier) later.

---

## Step 3 — Host the site (2 minutes, free)

### Option A: Netlify (easiest)

1. Go to https://app.netlify.com — sign up free with GitHub.
2. Click **"Add new site" → "Deploy manually"**.
3. Drag and drop the `site/` folder.
4. The `_headers` file inside already tells Netlify to send the
   required COOP/COEP headers.
5. Your site is live at `https://<random-name>.netlify.app`.

### Option B: Vercel (alternative)

Copy the `vercel.json` from this repo into `site/`, then:

```bash
npm install -g vercel
cd site
vercel --prod
```

---

## Step 4 — Play!

### You (host):
1. Open `https://<your-site>.netlify.app?netplay=https://cricket07-netplay.<you>.workers.dev`
2. First visit: pick your Cricket 07 game folder (copied into browser
   storage once, never uploaded).
3. Click **Play Multiplayer → Create Room**.
4. Under "Server location", pick **Western Europe** (best for
   India <-> UK).
5. Send the **room code** or **invite link** to your friend.

### Your friend (joins):
1. Open the same site URL (with the same `?netplay=...`).
2. Pick their own Cricket 07 folder on first visit.
3. Click **Play Multiplayer → Join** and enter the room code.

### In the lobby:
- You'll see both players, their ping, and the auto-calculated input
  delay.
- The host clicks **Start Match**.
- Both games boot into Cricket 07 with fresh saves. Pick your teams
  and play!

---

## Latency expectations (India <-> UK)

- **Round trip**: ~120-180ms through the Cloudflare room server.
- **Auto input delay**: likely 6-8 frames (~100-133ms), which the game
  sets automatically.
- **Playability**: Very good for cricket — you're making decisions
  (shot selection, bowling type) not twitch-reacting. The delay feels
  like a slight lag but won't spoil the game.

## Troubleshooting

- **"No WebGPU"**: Use Chrome or Edge (latest version). Firefox doesn't
  support WebGPU yet.
- **Game won't start in lobby**: Both players must have the **exact
  same game files and build**. Same .exe, same Data folder.
- **High ping / stuttering**: Try a wired connection. Close other
  tabs/apps using bandwidth. If your ISP uses symmetric NAT and the
  relay is slow, set up the free TURN keys (Step 2c).
- **Build fails at export.sh**: Make sure your Cricket07.exe is the
  unprotected version (no SafeDisc). The build checks against
  `profiles/cricket07.patches.json`.
