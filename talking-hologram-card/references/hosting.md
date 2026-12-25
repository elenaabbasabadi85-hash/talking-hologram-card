# Hosting

`site/` is a plain folder: `index.html`, `contact.vcf`, `assets/`. It needs no server code. HTTPS is required, otherwise phones block the tilt sensor.

**Best: a subdomain the person owns.** Example with Vercel:
1. Create a new project from the `site/` folder. Leave an existing website's project alone.
2. Project > Settings > Domains: add `card.theirname.com`.
3. At the domain provider, add the DNS record Vercel shows.
4. Put that address in `url` in the config, build again, upload again.

Netlify, Cloudflare Pages and GitHub Pages work the same way. On GitHub Pages the phone number and video sit in a public repository; tell the person first.

**Ordinary hosting (cPanel, DirectAdmin):** make a folder such as `public_html/card`, upload the contents of `site/` into it, switch SSL on. The address is then `https://theirname.com/card/`; paths in the page are relative, so a subfolder works.

**Which one:** for visitors in Iran, a local host and a `.ir` domain usually load faster and without a VPN; foreign hosts may not open on every connection. Vercel's free plan is for non-commercial use only, so check the plan before using it for a business.

**Making cards for clients:** the domain and hosting account belong in the client's name. The address is printed, and one maker's account should not be able to switch off everyone's card.

**Changing an existing site**: ask before touching it, and check afterwards that its home page still opens.

**Check from outside**: open the address in a private window, without being signed in, on mobile data. If the audience is in a country with filtering, someone there has to open it without a VPN; this cannot be tested from elsewhere.

**Moving later**: keep the address and point it to the new host. The printed cards keep working.
