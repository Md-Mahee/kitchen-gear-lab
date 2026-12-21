# KitchenGearLab — static kitchen gadget blog

A self-contained, responsive HTML/CSS/JavaScript site adapted from the supplied Pet Accessories project. No build step, database, paid API, external font service or JavaScript framework is required.

## Launch

1. Extract this folder and place its contents in the root of a GitHub repository (or select this folder as the project root).
2. Import the repository into Vercel. Choose **Other** for the framework preset; leave the build command unset and use the repository root as the output directory. The provided `vercel.json` supports clean URLs and security/cache headers.
3. Deploy. Once you own the intended domain, add it to the Vercel project and follow the host's DNS instructions.
4. **Before public indexing:** replace every occurrence of `https://kitchengearlab.com` in HTML, XML, robots.txt and JSON-LD if your actual domain differs. The example domain is an unverified assumption.
5. Confirm the contact mailbox inherited from the source website (search for `mail.me.nasir3@gmail.com`). Change all occurrences if necessary. The default form opens the visitor's email client; it does not send directly. To use an external form service, put your verified service URL in the form's `data-endpoint` attribute, change the submit button text, and update the privacy policy. Never include secret keys in client-side HTML.
6. Review the legal and policy pages against the site's actual owner, jurisdiction, data practices and any affiliate programs before launch. They are starter copy, not legal advice.
7. No affiliate tracking IDs, tracking scripts or model-specific product recommendations are injected. Add actual approved affiliate links and a clearly visible article disclosure when applicable.

## Local preview

Run the included clean-URL preview server with Python 3.10+:

```bash
python tools/preview.py
```

Open http://localhost:8000 in a browser. Opening individual HTML files directly from the file system will not load the root-relative links and search index correctly.

## Structure

- `index.html`: homepage, category cards, featured guide, recent articles, editorial information.
- `kitchen-appliances/`, `food-prep-tools/`, `cooking-baking-tools/`, `kitchen-storage-organization/`: category indexes with one starter article each.
- `author/editorial-team.html`: collective editorial byline; no fabricated named author.
- `about-us.html`, `contact-us.html`, `editorial-policy.html`, `privacy-policy.html`, `affiliate-disclosure.html`, `terms-and-conditions.html`.
- `404.html`: custom missing page.
- `assets/css/style.css`, `assets/js/main.js`: shared layout, mobile navigation, search, reading progress and contact validation.
- `images/`: locally hosted optimized editorial illustrations and social image.
- `search-index.json`, `sitemap.xml`, `feed.xml`, `robots.txt`: article discovery, feeds and SEO.
- `tools/preview.py`: optional local preview only.

## Adding a new article

Copy an existing article into the correct category as a distinct descriptive slug (e.g. `food-prep-tools/new-guide.html`). Replace the content, title, description, canonical URL, social tags, BlogPosting schema, breadcrumb links, byline/dates, cover image and table-of-contents anchors. Add the article card to the category index and optionally the homepage, update `search-index.json`, add its canonical URL to `sitemap.xml`, and publish its RSS entry in `feed.xml`. Use the clean extensionless path in internal links.

Editorial images are illustrative original AI-generated photography, not evidence of actual product testing. The starter guides describe generic buying criteria without claiming first-hand testing, fixed prices or independently verified product rankings.
