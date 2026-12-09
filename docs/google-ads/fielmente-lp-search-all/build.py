"""Source of truth for the Dec 2026 ad build in Google Ads campaign Fielmente_LP_Search_ALL
(account Fielmente_Main, 127-925-2301, campaign ID 24451106091).

Run:  python3 build.py
It checks every Google Ads character limit and writes the bulk-upload CSVs next to this file:
  rsa_upload.csv     new responsive search ads (Tools > Bulk actions > Uploads)
  assets_upload.csv  campaign-level sitelinks, callouts and structured snippets

Claims used in the copy are the ones each landing page already shows (content/pages.ts).
If a page's stats change, change the matching ad here and re-upload.
"""
import csv
import pathlib
import re

CAMPAIGN = "Fielmente_LP_Search_ALL"
SITE = "https://lp.fielmente.com"
HERE = pathlib.Path(__file__).parent

H1 = "HEADLINE_1"  # pin marker

# Each ad: ad group, final URL path, display paths, headlines (text or (text, pin)), descriptions.
ADS = [
    # ---------------- Hospitality Marketing (priority) ----------------
    dict(group="LP - Hospitality Marketing", url="/hospitality", p1="hospitality", p2="agency",
         name="Hospitality A - keyword pinned",
         h=[("Hospitality Marketing Agency", H1), ("Hospitality Marketing Experts", H1),
            ("Hospitality Digital Marketing", H1),
            "Marketing for Hotels & Resorts", "More Direct Bookings, Less OTA", "500+ Brands Since 2020",
            "Google & Meta Business Partner", "Get a Free Marketing Audit", "Ads, SEO, Social & Websites",
            "Hotels, Villas, Cafés & More", "1,000+ Campaigns Delivered", "Hospitality Specialists",
            "Book a Free Strategy Call", "Offices in Gurugram & Dubai", "Fill Rooms & Tables Year-Round"],
         d=["Ads, SEO, social media, websites and OTA management built for hospitality brands.",
            "500+ hotels, resorts, cafés and restaurants grown since 2020. Get a free consultation.",
            "Turn searches into direct bookings with Google & Meta Ads run by hospitality specialists.",
            "Free audit of your ads, website and OTA listings, with a clear plan to grow bookings."]),
    dict(group="LP - Hospitality Marketing", url="/hospitality", p1="hotels", p2="restaurants",
         name="Hospitality B - proof & benefits",
         h=["{KeyWord:Hospitality Marketing}", "Hospitality Advertising Agency", "Grow Direct Bookings Online",
            "Marketing for Hotels & Cafés", "One Team for Ads, SEO & Social", "Sales & Marketing Automation",
            "Eazotel Booking Engine & CRM", "95% Client Retention", "Talk to a Hospitality Expert",
            "Free Consultation Today", "India, UAE & UK Clients", "Hotels, Resorts & Restaurants",
            "Reduce OTA Commission Costs", "Get More Guests This Season", "Results You Can Track"],
         d=["One partner for Google & Meta Ads, SEO, social and booking websites. Talk to us today.",
            "From boutique homestays to resorts and restaurants, we market every hospitality business.",
            "Google Partner and Meta Business Partner. 1,000+ campaigns delivered for hospitality.",
            "Get a free consultation and a growth plan for more direct bookings and fewer OTA fees."]),

    # ---------------- Resort Marketing (priority) ----------------
    dict(group="LP - Resort Marketing", url="/resort", p1="resort", p2="agency",
         name="Resort A - keyword pinned",
         h=[("Resort Marketing Agency", H1), ("Resort Digital Marketing", H1), ("Marketing for Resorts", H1),
            "Fill Your Resort Year-Round", "More Direct Resort Bookings", "Free Resort Marketing Audit",
            "Google & Meta Ads for Resorts", "Resort SEO & Google Maps", "Glamping, Villas & Homestays",
            "Avg. 2.4x ROAS on Ads", "Cut OTA Commissions", "Weekend & Off-Season Demand",
            "Booking Engine Built In", "500+ Properties Served", "Google Partner Agency"],
         d=["Google & Meta Ads, SEO, websites and OTA management that fill your resort every season.",
            "Turn off-season gaps into direct bookings with campaigns built for resorts and getaways.",
            "Resorts, glamping, villas and homestays. Get a free audit and a clear plan to grow.",
            "Direct booking website with the Eazotel engine, plus ads that drive guests to book."]),
    dict(group="LP - Resort Marketing", url="/resort", p1="resorts", p2="direct-bookings",
         name="Resort B - proof & benefits",
         h=["{KeyWord:Resort Marketing Company}", "Resort Advertising Agency", "Increase Resort Bookings",
            "Marketing for Luxury Resorts", "Wellness & Nature Retreats", "Rank Higher on OTAs & Google",
            "Instagram Reels for Resorts", "Free Audit for Your Resort", "Talk to a Resort Expert",
            "Fewer OTA Fees, More Direct", "+38% Avg. Direct Revenue Lift", "Offices in Gurugram & Dubai",
            "Plan Your Peak Season Now", "Resort Revenue Management", "Since 2020 in Hospitality"],
         d=["Hill, beach, jungle or wellness resort: we bring guests who book direct on your website.",
            "Ads, SEO, Instagram and OTA ranking, managed by a team that specialises in hospitality.",
            "Our properties average a +38% lift in direct revenue. Get your free resort audit.",
            "Free resort audit covering your ads, website, Google Maps and OTA listings. Book now."]),

    # ---------------- Hotel Marketing (priority) ----------------
    dict(group="LP - Hotel Marketing", url="/hotel", p1="hotel", p2="agency",
         name="Hotel A - keyword pinned",
         h=[("Hotel Marketing Agency", H1), ("Hotel Digital Marketing", H1), ("Hotel Marketing Services", H1),
            "Grow Direct & OTA Bookings", "+38% Avg. Direct Revenue", "95% Client Retention",
            "Google & Meta Ads for Hotels", "Hotel SEO & Google Maps", "OTA & Revenue Management",
            "WhatsApp AI Answers 24/7", "Free Hotel Marketing Audit", "Book a Free Consultation",
            "Less OTA Commission", "Hotels in India, UAE & UK", "Google Partner Agency"],
         d=["Ads, SEO, OTA and revenue management, WhatsApp marketing and branding for hotels.",
            "Fill more rooms at better rates. Get a free consultation with our hotel marketing team.",
            "Google & Meta Ads that drive direct bookings, plus SEO that puts you on Google Maps.",
            "Clients average a +38% lift in direct revenue. Book your free hotel consultation today."]),
    dict(group="LP - Hotel Marketing", url="/hotel", p1="hotels", p2="direct-bookings",
         name="Hotel B - proof & benefits",
         h=["{KeyWord:Hotel Marketing Company}", "Hotel Advertising Agency", "Increase Hotel Bookings",
            "Direct Booking Marketing", "Hotel Marketing Consultants", "Sell More Rooms Direct",
            "Higher Rank on OTAs & Maps", "Every Enquiry Answered 24/7", "Booking Engine & Hotel CRM",
            "1,000+ Campaigns Delivered", "Talk to a Hotel Marketer", "Get Your Free Hotel Audit",
            "Meta Business Partner", "Boutique to Business Hotels", "Fill Weekday & Weekend Rooms"],
         d=["One team for ads, SEO, OTAs, revenue and WhatsApp, so every channel sells more rooms.",
            "Stop losing margin to OTAs. Build direct bookings with ads, SEO and a booking engine.",
            "From boutique stays to business hotels, we grow occupancy and revenue per room.",
            "Free consultation: we review your ads, website, OTA listings and rates, then share a plan."]),

    # ---------------- Other active ad groups: one new ad each ----------------
    dict(group="LP - Website Development", url="/website-development", p1="hotel-websites", p2="free-review",
         name="Websites B",
         h=["{KeyWord:Hotel Website Development}", "Websites Built to Book Direct", "Booking Engine Built In",
            "Fast, Mobile-First Hotel Sites", "Resort Website Design", "Hotel Website Developers",
            "SEO-Ready From Day One", "Free Website Review", "Cut OTA Fees With Direct Sales",
            "Homestay & Villa Websites", "Get a Free Website Review", "Websites for Hotels & Resorts",
            "Google Partner Agency", "Fast-Loading, Easy to Update", "Turn Visitors Into Bookings"],
         d=["Fast, beautiful hotel websites with the Eazotel booking engine built in. Free review.",
            "Turn website visitors into direct bookings with mobile-first design and a booking engine.",
            "Hotels, resorts, villas and homestays. SEO-ready sites that save you OTA commission.",
            "Get a free review of your current website and a plan to win more direct reservations."]),
    dict(group="LP - Branding", url="/branding", p1="hotel-branding", p2="free-review",
         name="Branding B",
         h=["{KeyWord:Hotel Branding Agency}", "Brands Guests Remember", "Logo, Identity & Launch",
            "Resort Branding Agency", "Restaurant & Café Branding", "From Logo to Launch",
            "Brand Strategy for Hotels", "Free Brand Review", "Hospitality Branding Experts",
            "Strategy, Logo & Identity", "Launch a New Property Right", "Rebrand Your Hotel or Resort",
            "Websites That Match Your Brand", "Get a Free Brand Review", "Hotels, Resorts & F&B Brands"],
         d=["Strategy, logo, identity, website and launch for hotels, resorts and restaurants.",
            "Opening or rebranding? Build a brand guests remember and book. Get a free brand review.",
            "Hospitality branding that carries from your logo to your website and social media.",
            "Hotel, resort and F&B branding by a team that specialises in hospitality. Talk to us."]),
    dict(group="LP - Social Media", url="/social-media", p1="social-media", p2="hotels",
         name="Social B",
         h=["{KeyWord:Hotel Social Media Agency}", "Instagram for Hotels & Resorts", "Reels That Sell the Stay",
            "Professional Hotel Shoots", "Content That Drives Bookings", "Instagram & Facebook Managed",
            "Free Profile Review", "Resort Social Media Agency", "Community Management Included",
            "Strategy, Content & Community", "Turn Followers Into Guests", "Get a Free Profile Review",
            "Hospitality Content Experts", "Photo & Reel Production", "Make People Want to Stay"],
         d=["Instagram and Facebook strategy, content and community management for hotels.",
            "Reels and photo shoots that make people want to stay, and posts that drive bookings.",
            "Resorts, hotels, villas and cafés. Get a free review of your Instagram profile today.",
            "We plan, shoot, post and reply, so your social media brings in direct enquiries."]),
    dict(group="LP - Google & Meta Ads", url="/google-ads", p1="hotel-ads", p2="free-audit",
         name="Ads B",
         h=["{KeyWord:Hotel Google Ads Agency}", "Ads That Fill Rooms", "Not Just Clicks, Bookings",
            "Meta Ads for Hotels & Resorts", "Google Partner Agency", "Meta Business Partner",
            "Hotel PPC Management", "Free Hotel Ads Audit", "Every Rupee Working for You",
            "1,000+ Campaigns Delivered", "Resort Advertising Experts", "Track Every Booking & Lead",
            "Get a Free Ads Audit", "Search, Display & Instagram", "Retarget Website Visitors"],
         d=["High-ROI Google and Meta campaigns for hotels and resorts that drive direct bookings.",
            "Google Partner and Meta Business Partner with 1,000+ hospitality campaigns delivered.",
            "Search, Instagram and retargeting ads managed by hospitality ad specialists. Free audit.",
            "Already running ads? Get a free audit of your account and see where budget is wasted."]),
    dict(group="LP - Hotel SEO", url="/seo", p1="hotel-seo", p2="google-maps",
         name="SEO B",
         h=["{KeyWord:Hotel SEO Agency}", "Rank on Google & Google Maps", "Local SEO for Hotels",
            "Get Booked Direct From Search", "Top 3 in 90 Days (Avg.)", "2x More Calls From Maps",
            "Resort SEO Services", "Google Business Profile Setup", "Free Hotel SEO Audit",
            "Be Found by Nearby Travellers", "SEO for Hotels & Homestays", "Content, Links & Technical SEO",
            "Get Your Free SEO Audit", "Outrank OTAs on Your Name", "Hospitality SEO Specialists"],
         d=["Rank on Google Search and Google Maps. Top 3 in 90 days on average. Free SEO audit.",
            "Local SEO and Google Business Profile management that brings calls and direct bookings.",
            "Technical SEO, content and reviews for hotels, resorts and homestays across India.",
            "Find out why guests book OTAs instead of you. Get a free SEO audit of your hotel site."]),
    dict(group="LP - Wellness Marketing", url="/wellness", p1="wellness", p2="retreats",
         name="Wellness B",
         h=["{KeyWord:Wellness Resort Marketing}", "Ayurveda Retreat Marketing", "Yoga & Detox Retreat Marketing",
            "Spa Resort Marketing Agency", "More Wellness Retreat Bookings", "Reach Wellness Travellers",
            "Google Ads for Retreats", "Wellness Retreat SEO", "Free Wellness Marketing Audit",
            "Direct Bookings, Fewer OTAs", "Website & Booking Engine", "Marketing for Wellness Stays",
            "Get a Free Wellness Audit", "Ayurveda, Yoga, Detox & Spa", "Hospitality Marketing Experts"],
         d=["Reach guests searching for Ayurveda, yoga, detox and spa stays, and get them to book.",
            "Google Ads, SEO, websites and OTAs for wellness and Ayurveda retreats. Free audit.",
            "Fill wellness programmes year-round with campaigns built for retreat seekers.",
            "Get a free audit of your retreat's ads, website and listings, plus a plan to grow."]),
]

SITELINKS = [  # text <=25, descriptions <=35 each
    ("Google & Meta Ads", "/google-ads", "Ads that fill rooms, not clicks", "Free ads audit for your property"),
    ("Hotel SEO & Google Maps", "/seo", "Rank on Search and Google Maps", "Get a free hotel SEO audit"),
    ("Hotel Website Design", "/website-development", "Sites built to book direct", "Eazotel booking engine built in"),
    ("Resort Marketing", "/resort", "Fill every season with guests", "Free resort marketing audit"),
    ("Hotel Marketing", "/hotel", "Grow direct and OTA bookings", "Free hotel consultation"),
    ("Hospitality Marketing", "/hospitality", "Hotels, villas, cafés and more", "500+ brands since 2020"),
    ("OTA Management", "/ota-management", "Rank higher on every OTA", "Listings, parity and ranking"),
    ("Revenue Management", "/revenue-management", "Sell every room at right rate", "Pricing and OTA rates weekly"),
    ("Social Media & Reels", "/social-media", "Instagram that sells the stay", "Free profile review"),
    ("Hotel CRM & WhatsApp AI", "/hotel-crm", "Every enquiry answered 24/7", "Book a free demo"),
    ("Hotel Branding", "/branding", "From logo to launch", "Free brand review"),
    ("Wellness Resort Marketing", "/wellness", "Ayurveda, yoga and spa stays", "Free wellness marketing audit"),
]

CALLOUTS = [  # <=25 each
    "Google Partner Agency", "Meta Business Partner", "Free Marketing Audit", "Free Consultation",
    "Hospitality Specialists", "Serving Hotels Since 2020", "Offices in India & Dubai", "Eazotel Booking Engine",
    "WhatsApp AI Lead Replies", "Built for Direct Bookings", "1,000+ Campaigns Run", "95% Client Retention",
]

SNIPPETS = [  # header from Google's list; 3-10 values <=25 each
    ("Service catalog", ["Google & Meta Ads", "Hotel SEO", "Website Design", "OTA Management",
                         "Revenue Management", "Social Media", "Branding", "Hotel CRM"]),
    ("Types", ["Hotels", "Resorts", "Homestays", "Villas", "Glamping", "Wellness Retreats",
               "Cafés", "Restaurants"]),
]


def visible_len(text: str) -> int:
    """Length Google checks: for {KeyWord:default} it is the default text."""
    return len(re.sub(r"\{KeyWord:([^}]*)\}", r"\1", text, flags=re.I))


def check():
    errors = []
    for ad in ADS:
        heads = [h if isinstance(h, str) else h[0] for h in ad["h"]]
        if not 3 <= len(heads) <= 15:
            errors.append(f"{ad['name']}: {len(heads)} headlines")
        if len(set(h.lower() for h in heads)) != len(heads):
            errors.append(f"{ad['name']}: duplicate headline")
        for h in heads:
            if visible_len(h) > 30:
                errors.append(f"{ad['name']}: headline {visible_len(h)} chars: {h}")
            if "!" in h:
                errors.append(f"{ad['name']}: '!' in headline: {h}")
        if not 2 <= len(ad["d"]) <= 4:
            errors.append(f"{ad['name']}: {len(ad['d'])} descriptions")
        for d in ad["d"]:
            if len(d) > 90:
                errors.append(f"{ad['name']}: description {len(d)} chars: {d}")
        for p in ("p1", "p2"):
            if len(ad[p]) > 15 or "/" in ad[p]:
                errors.append(f"{ad['name']}: {p} '{ad[p]}'")
    for text, _url, d1, d2 in SITELINKS:
        if len(text) > 25:
            errors.append(f"sitelink text {len(text)}: {text}")
        for d in (d1, d2):
            if len(d) > 35:
                errors.append(f"sitelink desc {len(d)}: {d}")
    if len({s[1] for s in SITELINKS}) != len(SITELINKS):
        errors.append("sitelinks share a final URL")
    for c in CALLOUTS:
        if len(c) > 25:
            errors.append(f"callout {len(c)}: {c}")
    for header, values in SNIPPETS:
        if not 3 <= len(values) <= 10:
            errors.append(f"snippet {header}: {len(values)} values")
        for v in values:
            if len(v) > 25:
                errors.append(f"snippet value {len(v)}: {v}")
    return errors


def write_rsa_csv(path):
    cols = ["Action", "Campaign", "Ad group", "Ad type", "Status"]
    for i in range(1, 16):
        cols += [f"Headline {i}", f"Headline {i} position"]
    for i in range(1, 5):
        cols += [f"Description {i}", f"Description {i} position"]
    cols += ["Path 1", "Path 2", "Final URL"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for ad in ADS:
            row = {"Action": "Add", "Campaign": CAMPAIGN, "Ad group": ad["group"],
                   "Ad type": "Responsive search ad", "Status": "Enabled",
                   "Path 1": ad["p1"], "Path 2": ad["p2"], "Final URL": SITE + ad["url"]}
            for i, h in enumerate(ad["h"], 1):
                text, pin = (h, "") if isinstance(h, str) else h
                row[f"Headline {i}"] = text
                row[f"Headline {i} position"] = "1" if pin == H1 else ""
            for i, d in enumerate(ad["d"], 1):
                row[f"Description {i}"] = d
            w.writerow(row)


def write_assets_csv(path):
    cols = ["Action", "Asset action", "Campaign", "Level", "Asset type", "Sitelink text", "Description line 1",
            "Description line 2", "Final URL", "Callout text", "Structured snippet header",
            "Structured snippet values"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        base = {"Action": "Add", "Campaign": CAMPAIGN, "Level": "Campaign"}
        for text, url, d1, d2 in SITELINKS:
            w.writerow({**base, "Asset action": "Create new", "Asset type": "Sitelink", "Sitelink text": text,
                        "Description line 1": d1, "Description line 2": d2, "Final URL": SITE + url})
        for c in CALLOUTS:
            w.writerow({**base, "Asset type": "Callout", "Callout text": c})
        for header, values in SNIPPETS:
            w.writerow({**base, "Asset type": "Structured snippet", "Structured snippet header": header,
                        "Structured snippet values": ";".join(values)})


def write_snippets_csv(path):
    """Snippets only: this is what was applied on 7 Dec 2026 (sitelinks/callouts held back, see README)."""
    cols = ["Action", "Campaign", "Level", "Asset type", "Structured snippet header", "Structured snippet values"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for header, values in SNIPPETS:
            w.writerow({"Action": "Add", "Campaign": CAMPAIGN, "Level": "Campaign",
                        "Asset type": "Structured snippet", "Structured snippet header": header,
                        "Structured snippet values": ";".join(values)})


if __name__ == "__main__":
    problems = check()
    if problems:
        raise SystemExit("\n".join(problems))
    write_rsa_csv(HERE / "rsa_upload.csv")
    write_assets_csv(HERE / "assets_upload.csv")
    write_snippets_csv(HERE / "snippets_upload.csv")
    print(f"OK: {len(ADS)} ads, {len(SITELINKS)} sitelinks, {len(CALLOUTS)} callouts, {len(SNIPPETS)} snippets")
