# Structure and navigation

| Rule | Check |
| --- | --- |
| Top navigation has 3-7 items, labelled in the customer's words ("Menu", "Prices", "Book"), never the company's ("Solutions", "Offerings"). | count the nav links at 1440 |
| The primary action is a button in the header on every page and stays reachable on a phone (header or a sticky bar). | the build's header partial; screenshot at 375 |
| The current page is marked, visually and with `aria-current="page"`. | build.mjs does it from site.json |
| The phone menu is a real button with `aria-expanded`, closes on Escape and on a link tap. | the site kit's site.js |
| **A task step keeps the visitor in it.** A step of a booking, order or checkout (not the page that introduces it) wraps its form in `<section class="task">`: on a phone the kit hides the menu and keeps the logo, and the step gives its own back link to the step before. The full header returns on the success page. | screenshot of the step at 375 |
| No tab bar fixed to the bottom of a website and no gestures of its own (swipe to go back, long press): the browser and the phone own those. A sticky bar for the one action is the exception; the signed-in screens of a product may have tabs ([app screens](app-screens.md)). | the critic on the 375 pages |
| The footer carries contact (a tappable phone, email, address with a map link), hours for a local business, legal links and socials. | the critic's page review |
| Exactly one h1 per page, and headings never skip a level. | meter rules H1_COUNT and HEADING_SKIP |
| A real 404 page that offers the main pages and a way home, sent with status 404. | the kit's 404 page and serve.mjs |
| Breadcrumbs only when pages are three or more levels deep. | the sitemap |
| Readable, stable paths (`/prices/`, never `/page?id=3`); the language in the path on a multilingual site. | site.json |
| Every link reaches a built page or file. | build.mjs fails on a link that does not resolve |

## Site types and their usual pages

| Type | Pages |
| --- | --- |
| One-page | one page with anchored sections; still a 404 page |
| Brochure | home, about, services or menu, prices, contact; 4-8 pages. A menu or price page prints cleanly on paper (the site kit's print style): check it in print preview. |
| Shop | home, category, product, cart, about, contact, delivery and returns |
| Booking | home, services, booking, about, contact |
| Portfolio | home (work), project pages, about, contact |
| Content | home, article list, article, about, contact |
| Event | one page plus schedule, speakers, tickets, venue |
| SaaS | home, product or features, pricing, about, contact, legal |

Pages a type lists are a start, not a template: drop what the business does not have, add what it does.
