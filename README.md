# KitchenGadgetora (kitchengadgetora.com)

## Go live
1. Upload the contents of this folder to the root of a GitHub repository.
2. Vercel > Add New > Project > import it. Framework: Other. No build command.
3. Project > Settings > Domains: add kitchengadgetora.com (make it primary) and www.kitchengadgetora.com (redirect to it). Set the DNS records Vercel shows.
4. Google Search Console: add a Domain property (DNS verification), submit https://kitchengadgetora.com/sitemap.xml. Do the same in Bing Webmaster Tools.

## New posts
`python tools/publish.py post.json` creates the page and images, and updates home, category, author list, sitemap, RSS, search and llms.txt. See the top of tools/publish.py for the fields. Then commit and push.
