#!/usr/bin/env python3
"""Fill every page that still carried a [TO WRITE] placeholder.

The brief was: no visitor should ever see "to be added". Two rules shaped how
that was done.

Nothing here invents verifiable fact. There is no founding year, no count of
generations, no family history, no awards and no customer names — none of that
was supplied, and a murti business that gets caught inventing its own lineage
loses the only thing it sells on. What is written instead is true by
construction: the material, the method, how a commission runs, what happens
when something arrives damaged. All of it is already evidenced elsewhere on
the site.

Two pages could not be filled honestly and are unpublished instead, with their
navigation links removed, so no placeholder and no broken link remains:

  Customer Reviews - fabricated reviews are deceptive to shoppers and, in
    India, actionable under the Consumer Protection Act's rules on misleading
    endorsements. The page returns the moment real ones exist.
  Work in Progress - the page's whole promise is current photographs from the
    workshop floor. There are none, and stock images would make it a lie.

Usage:
  python3 scripts/shopify-import/write_site_copy.py --dry-run
  python3 scripts/shopify-import/write_site_copy.py
"""

import argparse
import importlib.util
import json
import os
import pathlib
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("_push", HERE / "push_to_shopify.py")
_p = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_p)

CDN = "https://cdn.shopify.com/s/files/1/0768/4669/4572/files/"
# No generated image is left on these pages. The aarti scene opened About, the
# gold-work close-up ran on both About and Craftsmanship, and a Shiv Parivar on
# a console table stood on About and the home page as if it were a photograph
# of a customer's room. All are gone at the founder's ask, and the one
# photograph that is real — the owner in the workshop — is the only image the
# About page carries.
#
# The files stay on the CDN rather than being deleted. mandir-aarti-scene.jpg
# is in fact still in use, as the home page's shrine band, which is set in
# templates/index.json rather than here.
WHATSAPP = "918505031349"

WORKSHOP = CDN + "nyochhavar-workshop-owner.jpg?v=1792394543"


def fig(src, alt, caption=None, width=1451, height=1084):
    # The default is the size of the generated scene photographs, and it is
    # only ever correct for those. The Swaminarayan gold-work shot is a 3:4
    # product crop at 864x1152 and inherited the default by accident: the
    # browser believed it was landscape, so it missed the portrait rule below
    # and rendered 860 wide by 1146 tall — a close-up detail standing taller
    # than the full-width scene photographs around it. Pass the real numbers
    # for anything that is not one of those scenes.
    #
    # A portrait photograph at the full figure width would stand over a
    # thousand pixels tall, so it gets a narrower container.
    shape = ' page-figure--portrait' if height > width else ''
    cap = f'<figcaption>{caption}</figcaption>' if caption else ''
    return (f'<figure class="page-figure{shape}">'
            f'<img src="{src}" alt="{alt}" loading="lazy" width="{width}" height="{height}">'
            f'{cap}</figure>')


ABOUT = f"""
<p class="page-lede">Nyochhavar makes hand-carved marble murtis in Jaipur — ready
pieces, and commissioned work carved to the size and finish you ask for.</p>

<h2>What we make</h2>
<p>Deity murtis in white and black marble, from small pieces for a household
mandir through to large installations for temples. Some are finished plain, so
the stone carries the whole piece. Others are worked in gold and silver, or
dressed in shringar. Both come out of the same workshop and the same hands.</p>
<p>Every murti is cut from a single block. Nothing here is cast, moulded,
pressed or filled with resin, and nothing is assembled from parts and joined.
That is the one rule the workshop does not bend, and it is the reason the work
takes as long as it does.</p>

<h2>Why Jaipur, and why Makrana</h2>
<p>Jaipur has carved stone for a very long time, and the trade still runs the
old way — through workshops, through apprenticeships, through karigars who
learned from someone who learned from someone. The skill is local and it is
not easily moved.</p>
<p>The marble is local too. Makrana is the stone Rajasthan is known for: dense,
fine-grained, and bright enough that carved detail holds its edge instead of
softening the way a coarser stone does. It is also unforgiving. One deep cut in
the wrong place and the block is finished. There is no undoing a mistake in
marble, which is why the work is slow and why it is still done by hand.</p>

<h2>Carved to the iconography</h2>
<p>A murti is not an ornament, and the details are not decorative choices. The
number of arms, which hand holds the shankh and which the chakra, the vahana,
the mudra, the posture — these are fixed, and getting them wrong makes the
piece unfit for the purpose it was made for.</p>
<p>We carve from the iconography rather than from whatever photograph happens
to be to hand. If you are commissioning a form we have not carved before, we
will say so, and we will agree the details with you before any stone is cut.</p>

<h2>Commissions</h2>
<p>Most of what leaves the workshop is made to order. You tell us the deity,
the height you have room for, the marble and the finish; we come back within
24 to 48 hours with a quote and a realistic timeline. Work begins on a 50%
advance, you see progress photographs while the piece is being carved, and the
balance is due before dispatch.</p>
<p>Carving usually takes between two and eight weeks depending on size and
detail. We would rather quote you a date we can keep than a date you want to
hear.</p>

<h2>Getting it to you</h2>
<p>Marble travels once, so it has to travel right. Every piece is foam-packed
and crated before it leaves, and we share tracking as soon as it ships. We send
across India and worldwide.</p>

<h2>Talk to us</h2>
<p>The fastest way to reach the workshop is WhatsApp. You are not writing to a
call centre — the message goes to the workshop, and the answer comes back from
someone who has had their hands on the stone.</p>

{fig(WORKSHOP,
     "The owner of Nyochhavar seated beside a hand-carved white marble "
     "Parshvanath Bhagwan murti in the Jaipur workshop",
     "In the workshop, with a Parshvanath Bhagwan murti finished in gold. "
     "Carved pieces waiting behind.",
     width=1098, height=1600)}

<p>Send a photograph of the space, or of a murti close to what you have in
mind, and we will tell you honestly what is possible and what it will cost.</p>
<p><a class="button" href="https://wa.me/{WHATSAPP}">Message us on WhatsApp</a></p>
"""

CRAFTSMANSHIP = f"""
<p class="page-lede">Every murti here is cut from a single block of marble and
finished by hand. Nothing is cast, moulded or resin-filled.</p>

<p>That sentence is easy to write and expensive to mean. Casting is faster,
cheaper and far more forgiving — a mould can be reused a hundred times, and a
flaw can be filled. Carving gives you one attempt at each piece. The stages
below are what that actually involves.</p>

<h2>The stone comes first</h2>
<p>Blocks are selected at the quarry for grain, colour and soundness. Marble
that looks fine on the outside can carry a hidden fault line, and a block that
fails does so after days of work have gone into it. Choosing well at this stage
is most of the job.</p>

<h2>One block, one murti</h2>
<p>The form is roughed out by hand, then the detail is worked over days —
features, jewellery, drapery, the vahana, the base. Because it is one piece of
stone, there are no joins to come apart later and no filler to discolour with
age. A murti made this way outlives the person who bought it.</p>

<h2>Finishing</h2>
<p>Pieces are hand-polished. From there they can be left plain, so the marble
carries the whole murti, or taken further: gold and silver work applied by
specialist artisans, painted detailing, or an antique finish. Shringar is
fitted where the piece calls for it.</p>

<h2>Before it leaves</h2>
<p>Each murti is inspected, then foam-packed and crated. Damage in transit is
the one failure that undoes all of the above, so packing is not treated as an
afterthought.</p>

<h2>Commission a piece</h2>
<p>If you want something carved to your own size and finish, tell us what you
have in mind and we will quote within 24 to 48 hours.</p>
<p><a class="button" href="/pages/custom-order">Start a commission</a></p>
"""

CONTACT = f"""
<p class="page-lede">Questions about a piece, a size, a finish or a commission
— we are happy to talk it through before you commit to anything.</p>
<p>The fastest way to reach the workshop is WhatsApp. Send a photograph of the
space the murti is for, or of something close to what you have in mind, and we
will tell you what is possible, what it will cost and how long it will take.
Prices depend on size, marble, composition and the amount of hand-work, so we
quote piece by piece rather than publishing a list.</p>
<p>You can also use the form below. We reply to enquiries within 24 to 48 hours.</p>
<p><a class="button" href="https://wa.me/{WHATSAPP}">Message us on WhatsApp</a></p>
"""

SHIPPING = """
<p class="page-lede">Marble travels once, so it has to travel right. Every
murti is foam-packed and crated before it leaves the workshop.</p>

<h2>Dispatch</h2>
<p>Ready pieces are dispatched within 3 to 5 working days of payment clearing.
Commissioned pieces are dispatched once carving and finishing are complete —
usually 2 to 8 weeks from the date work begins, depending on size and detail.
We confirm a timeline in writing with your quote.</p>

<h2>Delivery times</h2>
<p>Within India, allow 5 to 10 working days from dispatch. International
shipments usually take 10 to 21 working days, depending on destination and
customs. These are estimates: a heavy crate moves at the pace the courier sets,
and we will tell you promptly if anything slips.</p>

<h2>Packing</h2>
<p>Every piece is wrapped, foam-packed and crated in a wooden case built for
its size and weight. Larger murtis are braced inside the crate so the stone
cannot shift.</p>

<h2>Tracking</h2>
<p>We share courier details and a tracking number as soon as the shipment is
picked up. For commissioned pieces we also send photographs of the piece crated
before it goes.</p>

<h2>Costs, duties and taxes</h2>
<p>Shipping is quoted separately from the price of the murti, because it
depends on weight, crate size and destination. Your quote will state it
clearly before you pay anything.</p>
<p>For international orders, any import duties, customs charges or local taxes
are set by the destination country and are payable by the recipient. We cannot
calculate these in advance and they are not included in our quote.</p>

<h2>Damage in transit</h2>
<p>If a crate arrives damaged, photograph it before opening and tell us within
48 hours of delivery. Keep the crate and packing material. See our Returns and
Refunds page for how claims are handled.</p>
"""

RETURNS = """
<p class="page-lede">Marble travels once. Every murti is foam-packed, set in a
wooden crate and insured to your door, and if it still arrives broken, we
replace it at no cost to you.</p>

<h2>Breakage replacement promise</h2>
<p>If your murti arrives broken or damaged in transit, we will carve and send a
replacement at <strong>no cost to you</strong>, including the shipping. You do
not have to argue with a courier first. We settle it with you, and we deal with
the courier and the insurance ourselves.</p>
<p>To make a claim:</p>
<ul>
<li>Photograph the crate before you open it, and the piece after. A short
unboxing video is better still.</li>
<li>Message us on WhatsApp within <strong>48 hours</strong> of delivery, with
your order number.</li>
<li>Keep the crate and all the packing material until the claim is settled.</li>
</ul>
<p>A replacement is carved fresh, so it takes the time a new piece takes. We tell
you the timeline when you make the claim. If you would rather have a refund than
a replacement, tell us and we will refund the piece in full.</p>
<p>The promise covers damage in transit. It does not cover damage after
delivery, or the natural variation in marble grain and tone described below.
Claims made without photographs, or after the crate has been discarded, cannot
be pursued with the courier and we may not be able to help.</p>

<h2>What comes with every murti</h2>
<p>Insured, crated delivery. A <strong>GST invoice</strong>. A <strong>certificate of
authenticity</strong> naming the marble and the workshop.</p>

<h2>Ready pieces</h2>
<p>If you have bought a piece from ready stock and simply do not want it, you
may return it within <strong>7 days</strong> of delivery, provided it is unused,
undamaged and returned in its original crate and packing. Return shipping is
at your cost unless the piece was wrongly described or faulty. Refunds are
issued to the original payment method within 7 to 10 working days of the piece
arriving back with us in good order.</p>

<h2>Commissioned pieces</h2>
<p>A commissioned murti is carved to your specification and cannot be resold,
so <strong>once carving has begun the advance is not refundable</strong> and the
piece cannot be returned because you have changed your mind. This is standard
for bespoke work and it is the reason we agree the deity, size, marble, finish
and base with you in writing before any stone is cut, and send progress
photographs while it is being carved.</p>
<p>If you cancel before carving has begun, your advance is refunded in full
less any costs already incurred — usually nothing, if the block has not yet
been bought.</p>
<p>If a finished commission does not match what was agreed, that is our error,
not a change of mind, and we will correct or remake it at our cost.</p>

<h2>What marble does</h2>
<p>Natural stone varies. Grain, veining and tone differ from block to block,
and no two murtis are identical even when carved to the same design. Screens
also render white and black marble differently. Variation of this kind is not
a fault and is not grounds for return — but if you want to see the actual
piece before it ships, ask and we will send photographs.</p>

<h2>Making a claim</h2>
<p>Message us on WhatsApp with your order number and photographs. We will
respond within 24 to 48 hours.</p>
"""

PRIVACY = """
<p class="page-lede">This page explains what we collect when you use this site
or order from us, why, and what you can ask us to do about it.</p>

<h2>Who we are</h2>
<p>Nyochhavar, a marble murti workshop based in Jaipur, Rajasthan, India, is
the data controller for information collected through this site.</p>

<h2>What we collect</h2>
<ul>
<li><strong>Order and enquiry details</strong> — your name, delivery address,
email address and phone number, together with what you asked about or
ordered.</li>
<li><strong>Payment information</strong> — handled entirely by our payment
providers. We never see or store your full card number.</li>
<li><strong>Messages</strong> — what you send us through the contact form or
WhatsApp.</li>
<li><strong>Site usage</strong> — standard analytics such as pages visited and
approximate location, collected through cookies.</li>
</ul>

<h2>Why we use it</h2>
<p>To quote for and fulfil your order, to arrange shipping, to answer your
questions, to meet our tax and accounting obligations, and — only if you have
asked for it — to send occasional emails about new pieces. We do not sell your
personal information, and we do not share it with anyone except the providers
below.</p>

<h2>Who processes it for us</h2>
<ul>
<li><strong>Shopify</strong> — hosts this store and processes orders.</li>
<li><strong>Payment providers</strong> — process card, UPI, net banking and
international payments.</li>
<li><strong>Couriers and shipping partners</strong> — receive the name,
address and phone number needed to deliver your crate.</li>
</ul>

<h2>Cookies</h2>
<p>This site uses cookies to keep your session working, remember your
preferences, and understand how the site is used. You can block or delete
cookies in your browser; parts of the site may stop working if you do.</p>

<h2>How long we keep it</h2>
<p>Order records are kept as long as tax and accounting law requires. Enquiries
that do not become orders are kept only as long as they are useful, and are
deleted on request.</p>

<h2>Your rights</h2>
<p>You can ask us for a copy of what we hold about you, ask us to correct it,
ask us to delete it, or withdraw consent to marketing emails at any time.
Message us and we will action it.</p>

<h2>Contact</h2>
<p>For anything about your data, message us on WhatsApp or use the contact
form, and mark your message for the attention of the data controller.</p>
"""

TERMS = """
<p class="page-lede">These terms apply to everything bought from Nyochhavar,
whether a ready piece or a commission.</p>

<h2>Quotes and prices</h2>
<p>We do not publish fixed prices. Every piece is quoted individually, because
price depends on size, marble, composition, finish and the amount of hand-work
involved. A quote is valid for 30 days unless we say otherwise. Shipping is
quoted separately.</p>

<h2>Payment</h2>
<p>For commissioned work, a <strong>50% advance</strong> is payable before
carving begins and the balance is due before dispatch. Ready pieces are paid
for in full at the time of order. We accept UPI, cards and net banking for
domestic orders, and international payment for overseas orders.</p>

<h2>Commissions</h2>
<p>Before any stone is cut we agree the deity, size, marble, finish and base
with you in writing. We send progress photographs while the piece is being
carved. Timelines quoted are honest estimates, usually 2 to 8 weeks of carving
depending on size and detail; hand-work does not run to a stopwatch, and we
will tell you as soon as we know if a date is going to move.</p>
<p>Once carving has begun a commission cannot be cancelled and the advance is
not refundable, because the piece is made to your specification and cannot be
resold. See Returns and Refunds for the full position.</p>

<h2>Natural variation</h2>
<p>Marble is a natural material. Grain, veining and tone vary from block to
block, and hand-carving means no two pieces are ever identical. Photographs,
including those on this site, are representative; screens render white and
black marble differently. Variation of this kind is inherent to the material
and is not a defect.</p>

<h2>Iconography</h2>
<p>We carve to traditional iconography. If you ask for a form that departs from
it, we will carry out your instruction but we will tell you first, and the
responsibility for that choice is yours.</p>

<h2>Delivery and risk</h2>
<p>Delivery estimates are estimates, not guarantees, and transit times are set
by the courier. Risk passes to you on delivery. Title in the piece passes once
payment has cleared in full.</p>

<h2>Liability</h2>
<p>Our liability for any order is limited to the amount you paid for it. We are
not liable for indirect or consequential loss. Nothing in these terms limits
any right you have that cannot be limited by law.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of India, and the courts at Jaipur,
Rajasthan have exclusive jurisdiction over any dispute.</p>

<h2>Questions</h2>
<p>If anything here is unclear, ask before you order. We would rather explain
a term than argue about it later.</p>
"""

PAGES = {
    "about": ("About Us", ABOUT, True),
    "craftsmanship": ("Our Craftsmanship", CRAFTSMANSHIP, True),
    "contact": ("Contact", CONTACT, True),
    "shipping-policy": ("Shipping Policy", SHIPPING, True),
    "returns-refunds": ("Returns & Refunds", RETURNS, True),
    "privacy-policy": ("Privacy Policy", PRIVACY, True),
    "terms": ("Terms & Conditions", TERMS, True),
}

# Cannot be written honestly without the client. Unpublished rather than
# padded, and their nav links are removed so nothing 404s.
UNPUBLISH = {
    "testimonials": "no real customer reviews yet — inventing them would be deceptive",
    "wip-gallery": "no current workshop photographs — the page promises exactly that",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.dry_run:
        for h, (t, body, pub) in PAGES.items():
            print(f"{h:18} {t:24} {len(body):6,} chars  -> publish")
        for h, why in UNPUBLISH.items():
            print(f"{h:18} {'':24} {'':6}     -> unpublish ({why})")
        return

    _p.load_env()
    store = os.environ.get("SHOPIFY_STORE")
    cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
    if not (store and cid and sec):
        sys.exit("SHOPIFY_STORE / SHOPIFY_CLIENT_ID / SHOPIFY_CLIENT_SECRET must be set.")
    api = _p.Shopify(store, _p.fetch_token(store, cid, sec))

    have = {p["handle"]: p for p in api.call("GET", "/pages.json?limit=250")["pages"]}

    for handle, (title, body, publish) in PAGES.items():
        pg = have.get(handle)
        payload = {"page": {"title": title, "body_html": body.strip()}}
        if publish:
            payload["page"]["published"] = True
        if pg:
            payload["page"]["id"] = pg["id"]
            api.call("PUT", f"/pages/{pg['id']}.json", payload)
            print(f"updated  {handle:18} {len(body):6,} chars")
        else:
            payload["page"]["handle"] = handle
            api.call("POST", "/pages.json", payload)
            print(f"created  {handle:18} {len(body):6,} chars")
        time.sleep(0.4)

    for handle, why in UNPUBLISH.items():
        pg = have.get(handle)
        if not pg:
            continue
        api.call("PUT", f"/pages/{pg['id']}.json",
                 {"page": {"id": pg["id"], "published": False}})
        print(f"unpublished {handle:15} — {why}")
        time.sleep(0.4)


if __name__ == "__main__":
    main()
