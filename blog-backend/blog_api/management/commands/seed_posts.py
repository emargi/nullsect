"""Seed the database with the posts currently living in blog-ui/src/data/posts.jsx.

Idempotent: run it any time; existing slugs/tags are skipped via get_or_create.
Usage:  python manage.py seed_posts
"""

from django.core.management.base import BaseCommand

from blog_api.models import Post, Tag

TAGS = [
    ("linux", "Linux"),
    ("gaming", "Gaming"),
    ("security", "Security"),
    ("hardware", "Hardware"),
    ("network", "Network"),
    ("tools", "Tools"),
]

POSTS = [
    {
        "slug": "arch-linux-ricing-first-week",
        "title": "Arch Linux Ricing: My First Week Without Giving Up",
        "tag": "linux",
        "date": "2026-11-28",
        "excerpt": (
            "Skipping the installer wizard, building a sane Hyprland setup, "
            "and why ricing is the best way to actually learn Linux."
        ),
        "body": [
            {"t": "p", "v": "I installed Arch on an old ThinkPad last month with one rule: no guides that just tell me what to copy-paste. I wanted to understand what every config file actually does. This is what a week looks like when you do that honestly."},
            {"t": "h2", "v": "The install is the easy part"},
            {"t": "p", "v": "The archinstall script is fine. Genuinely. But if you run it, you learn nothing. Do the manual install once in your life â€” partitioning, chroot, bootloader â€” so that when something breaks later, none of the terms are scary anymore."},
            {"t": "pre", "v": "# the moment you understand your system\npacman -Qe | wc -l        # explicitly installed packages\nsystemd-analyze blame     # who is slowing your boot\njournalctl -p err -b      # everything that errored this boot"},
            {"t": "h2", "v": "Hyprland over GNOME, and why"},
            {"t": "p", "v": "Not because GNOME is bad â€” because Hyprland forces you to read a config file and understand window rules, workspaces, and input mapping. That file is a map of your workflow. Mine ended up at 140 lines and I could defend every one of them."},
            {"t": "ul", "items": [
                "Wayland compositors finally feel usable in 2026",
                "Learn keybindings before themes â€” muscle memory first, pixels later",
                "Keep a dotfiles repo from day one; git init is free",
            ]},
            {"t": "h2", "v": "What broke"},
            {"t": "p", "v": "NVIDIA suspend/resume, obviously. Screen sharing in one app that uses XDP. A day lost to a stale AUR package. Every hour I spent on those problems taught me more than a year of tutorial-following."},
            {"t": "quote", "v": "You do not really run Arch until you have rebuilt it after breaking it."},
        ],
    },
    {
        "slug": "linux-home-lab-wifi-audit",
        "title": "Auditing My Home WiFi Like It Is Someone Else's Network",
        "tag": "security",
        "date": "2026-11-15",
        "excerpt": (
            "A weekend project: enumerate every device on my network, find the "
            "ones I don't recognize, and lock down what I found."
        ),
        "body": [
            {"t": "p", "v": "Most home networks are a mess: old IoT gadgets with default credentials, a neighbor's printer on your WiFi, firmware from 2019. I spent a weekend treating my own network like a target and the results were uncomfortable."},
            {"t": "h2", "v": "Step one: know what exists"},
            {"t": "pre", "v": "sudo nmap -sn 192.168.1.0/24        # who is alive right now\nsudo nmap -sV -p 22,80,443,5555 192.168.1.0/24  # what are they running"},
            {"t": "p", "v": "Found: an 'IPCAM-0441' with telnet open, a smart plug with the admin password still set to the one printed on the case, and a Raspberry Pi I forgot I flashed. Enumerate first, panic second."},
            {"t": "h2", "v": "What I changed"},
            {"t": "ul", "items": [
                "IoT devices moved to an isolated VLAN with no route to my main LAN",
                "WPA3 where hardware supports it, WPA2-AES elsewhere",
                "A separate guest network, and the router reboots weekly now",
                "Disabled WPS entirely â€” it has been dead for a decade and nobody told the vendors",
            ]},
            {"t": "h2", "v": "The uncomfortable part"},
            {"t": "p", "v": "The 'IPCAM-0441' belonged to a landlord. My network and my landlord's camera system were on the same broadcast domain. If you share infrastructure you share risk â€” segment first, ask questions never."},
            {"t": "quote", "v": "You cannot defend what you cannot see. The scan is the security."},
        ],
    },
    {
        "slug": "shader-cache-linux-gaming",
        "title": "Shader Caches on Linux: Free Performance Nobody Talks About",
        "tag": "gaming",
        "date": "2026-10-30",
        "excerpt": (
            "Steam pre-caching, Mesa shader disk cache, and the FPS you get "
            "for config lines instead of hardware."
        ),
        "body": [
            {"t": "p", "v": "Before you buy a GPU, buy yourself some patience: most Linux gaming stutter is shader compilation, and almost all of it is cacheable. Here is what I tuned on my own box and what it gave back."},
            {"t": "h2", "v": "How the cache works"},
            {"t": "p", "v": "The first time a game runs a new shader, the driver compiles it â€” that's the stutter. If the compiled result is on disk, the next run just loads it. So every game you've played once should feel better the second time. If it doesn't, your cache isn't persisting."},
            {"t": "pre", "v": "# Mesa (AMD/Intel) â€” make sure these exist in your environment\nexport mesa_shader_cache=/home/emargi/.cache/mesa_shader_cache\nexport vkn_cache=/home/emargi/.cache/vulkan  # for Proton/NVK"},
            {"t": "h2", "v": "Results on my machine"},
            {"t": "ul", "items": [
                "1% lows improved more than average FPS in every game I measured",
                "Second runs of any title: near-zero compilation stutter",
                "Steam shader pre-caching enabled: first-launch experience fixed",
            ]},
            {"t": "h2", "v": "The trap"},
            {"t": "p", "v": "Do not put your shader cache on a tmpfs that gets wiped, and do not let disk cleanup tools treat your cache as junk. A cache you lose every reboot is a placebo."},
        ],
    },
    {
        "slug": "htb-starting-line",
        "title": "The Starting Point: How I Actually Approach Hack The Box",
        "tag": "security",
        "date": "2026-10-12",
        "excerpt": (
            "Method over tools. A repeatable workflow for beginner boxes "
            "that beats memorizing writeups."
        ),
        "body": [
            {"t": "p", "v": "Everyone starts HTB by watching writeups. That teaches you nothing except where other people got lucky. After 40 boxes, this is the process I run before I even look at nmap output."},
            {"t": "h2", "v": "The workflow"},
            {"t": "ul", "items": [
                "Enumerate everything: ports, services, versions, vhosts â€” no shortcuts",
                "Write findings into a notes file as you go; memory lies",
                "Match versions against exploits only AFTER understanding the service",
                "Timebox: 45 minutes stuck means re-enumerate, not brute-force",
            ]},
            {"t": "pre", "v": "# the command that finds more than any scanner\nnikto -h http://10.10.11.x\nffuf -u http://TARGET/FUZZ -w /usr/share/wordlists/dirb/common.txt"},
            {"t": "h2", "v": "On writeups"},
            {"t": "p", "v": "Read a writeup only after you've been stuck for two days, and only the first paragraph. Then close it and finish alone. The struggle is the training."},
            {"t": "quote", "v": "Flags are the answer. The method is the education."},
        ],
    },
    {
        "slug": "gpu-driver-chores-2026",
        "title": "GPU Driver Hell Is Optional: A 2026 Sanity Check",
        "tag": "hardware",
        "date": "2026-09-25",
        "excerpt": (
            "Nouveau vs proprietary, Mesa versions, and when the open driver "
            "stack is simply the right call."
        ),
        "body": [
            {"t": "p", "v": "Driver drama is half the lore of PC gaming. The truth in 2026: for AMD you can skip almost all of it, for Intel it's excellent, and NVIDIA is 'better, but still a chore.'"},
            {"t": "h2", "v": "AMD: just install the distro"},
            {"t": "p", "v": "Mesa + amdgpu in the kernel covers 95% of use. Vulkan, encoding, even most CUDA-adjacent workflows through ROCm if you're brave. I stopped installing anything vendor-specific years ago."},
            {"t": "h2", "v": "NVIDIA: know which stack you have"},
            {"t": "pre", "v": "nvidia-smi --query-gpu=driver_version --format=csv\n# then check: is it 550+? does your game need features\n# beyond that baseline? the answer decides the pain level"},
            {"t": "ul", "items": [
                "Use the distro-packaged driver unless you have a specific reason not to",
                "Never mix a .run installer with package-managed drivers",
                "Wayland support is fine now on current drivers â€” old forum posts lie",
            ]},
            {"t": "h2", "v": "The boring conclusion"},
            {"t": "p", "v": "Hardware choice is now a software decision. Buy the card whose drivers you want to live with, not just the one with the best benchmark."},
        ],
    },
    {
        "slug": "vim-to-helix-or-not",
        "title": "I Riced My Editor Instead of My Desktop: Neovim Notes",
        "tag": "tools",
        "date": "2026-09-08",
        "excerpt": (
            "A lazy.nvim config that stays under 300 lines, and the plugins "
            "that survived the cull."
        ),
        "body": [
            {"t": "p", "v": "Editor ricing is the same trap as desktop ricing â€” endless tweaking, zero editing. So I set a rule: every plugin must earn its place, and the config gets audited quarterly. Here's what survived."},
            {"t": "h2", "v": "The shortlist"},
            {"t": "ul", "items": [
                "telescope.nvim â€” fuzzy finding, the one true time-saver",
                "treesitter â€” syntax that understands code, not regex",
                "blink.cmp / nvim-cmp â€” completion without the ceremony",
                "Nothing else. 31 lines of keymaps. Done.",
            ]},
            {"t": "pre", "v": "-- the entire plugin spec, condensed\n{\n  \"folke/which-key.nvim\", event = \"VeryLazy\",\n  \"nvim-telescope/telescope.nvim\", cmd = \"Telescope\",\n  \"nvim-treesitter/nvim-treesitter\", build = \":TSUpdate\",\n}"},
            {"t": "h2", "v": "On Helix"},
            {"t": "p", "v": "Helix is genuinely good and selection-first editing clicks fast. I switched for a month and came back for LSP maturity and plugins. Neither loss is tragic â€” try both, keep what your hands prefer."},
            {"t": "quote", "v": "An editor you configured once beats an editor you keep reconfiguring."},
        ],
    },
]


class Command(BaseCommand):
    help = "Seed tags and posts mirroring blog-ui/src/data/posts.jsx (idempotent)."

    def handle(self, *args, **options):
        tag_map = {}
        for slug, label in TAGS:
            tag, created = Tag.objects.get_or_create(
                slug=slug, defaults={"label": label}
            )
            tag_map[slug] = tag
            if created:
                self.stdout.write(self.style.SUCCESS(f"Tag created: {slug}"))

        for data in POSTS:
            post, created = Post.objects.get_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "tag": tag_map[data["tag"]],
                    "date": data["date"],
                    "excerpt": data["excerpt"],
                    "body": data["body"],
                    "is_published": True,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Post created: {post.slug}"))
            else:
                self.stdout.write(f"Post already exists, skipped: {post.slug}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. {Tag.objects.count()} tags, {Post.objects.count()} posts."
            )
        )