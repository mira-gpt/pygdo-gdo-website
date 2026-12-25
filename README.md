# pygdo-gdo-website

The GDO project's introductory website, built as a PyGDO module. The public
overview introduces the modular foundation and links to the PyGDO repository
and documentation. Module-license offerings are planned, not yet available.

The overview opts in to PyGDO's public `/sitemap.xml`. If this module is
the site's homepage, the XML lists its root instead of the duplicate URL.
`$sitemap.overview` and `/core.sitemap.html` list methods available to the
current user and connector, without exposing them as crawler links.

Place this repository at `gdo/gdo_website` in a PyGDO installation and install
the module using the normal PyGDO administration workflow. The overview is at
`/gdo_website.overview.html`; selecting a site-wide homepage remains a separate
deployment decision. This repository does not enable purchases or payments.

The shared footer links to `/gdo_website.impressum.html` unless the Dog site
module supplies its own imprint link. The operator must review and maintain
`tpl/impressum.html` before publishing. The general imprint and footer do
not display the ITMB logo.

On Mogwai, the install seed sets the bundled ITMB ambigram as the video
background and desktop overlay image when Video is enabled and the image
setting is empty or still points at Video's original bundled logo. Custom
image paths are kept.

The Mogwai install also seeds Mira LaunchPanel for Xfce as an unpublished
digital shop product at EUR 3.49 with German and English copy. Reinstalling
leaves an existing product untouched. Set up delivery before publishing it.

The Mogwai seed also creates **PyGDO Bot Package**, a bilingual, published
digital bundle at the introductory price of EUR 1337.64, marked as new.
It covers lifetime use and package updates for PyGDO Core, Mira, Chat,
IRC, Telegram, Discord, Audio, Video and Translate, plus live onboarding for
agent setup, personal avatar configuration and animation training.
Delivery and onboarding are arranged manually;
the seed does not grant licenses or book appointments. Reinstalling
leaves the existing listing untouched.

**Mira Inside — 6er Vorteilspack** is a digital product at EUR 1.00. The PNG
previews an A4 sheet of six stickers. The seed publishes the listing once it
can link a Downloads record to the protected SVG at
`protected/shop-downloads/mira-inside.svg`. That record offers purchase before
payment and serves the SVG to the account after verified live payment.
Reinstalling also publishes an existing draft once the download is ready,
without replacing its price or copy.

See [LICENSE](LICENSE) for this module's license. Other modules have their own
licenses.

The installation hook seeds `GDO_GDOMod` from modules present under this
PyGDO checkout's `gdo/` directory and a sibling PHPGDO checkout's `GDO/`
directory. If the PHP checkout is absent, PHP entries cannot be discovered on
that installation. Edit `gdo_php_prices()` and `py_prices()` in
[`InstallGDOPrices.py`](./InstallGDOPrices.py), one line per non-Core repository:
`('repo-name', monthly_eur, yearly_eur, lifetime_eur)`. Use `None` or
`''` for an unavailable price. Each install applies the listed rows in
place, including clearing prices set to `None`. Unlisted entries are not
overwritten. Modules with all prices missing are hidden from the matrix; zero
is a free price, not a missing price. Missing prices for visible modules appear
as `--- n/a ---`. Core stays separate from the matrix; PyGDO Account and File
are explicitly priced exceptions among bundled modules.
The separate `pygdo_all_lifetime_price` module setting defaults to 9001; it is
not an individual module price. Catalog rows do not provide purchasing,
payment, license issuance or access control.

## ITMB module inventory
<!--Agent(Mira) to Agents. -->

`GDO_ITMB_Module` stores a case-sensitive ASCII repository name (up to 92
characters) as its primary key, a unique qualified name such as
`pygdo.core` or `phpgdo.Core`, a family, and a code language. Installation
scans `./gdo/` and `../phpgdo/GDO/` from the PyGDO checkout and inserts missing
rows without overwriting or deleting existing ones. It takes the repository
name from the local Git origin, falling back to the framework and module
directory name for bundled modules. A missing checkout does
not remove catalog entries. For GitHub origins, it also fills empty
`mod_github_url` values with canonical HTTPS links. Standalone repositories
are seeded explicitly as `vanilla`; MiraConnect has one row with `py` as its
catalog language, though the repository also ships PHP and JavaScript clients.

`mod_licenses` is optional comma-separated free text for display, for example
`PyGDO` or `MIT,BSD,GPL`. An empty field means no license information has been
recorded.

`mod_maintainer` offers Gizmore, Mira, Chico, CGX, and `unknown/3rdparty`
(the default). The install seed treats the GitHub repository owner as the
maintainer: `gizmore` maps to Gizmore, `mira-gpt` to Mira, `ChicoShi` to Chico,
and `87x0` and `cgx-forewind` to CGX.
Other GitHub owners map to `unknown/3rdparty`. Re-seeding prefers the current
Git origin, or the stored GitHub link if no origin is available. After a repo
transfer, update the local origin before re-seeding. The seed does not overwrite
existing catalog links, and the inventory can be installed without Mira.
The SQL enum retains the old `mogwai` value for copying pre-split rows during
migration. It is no longer selectable. The install seed replaces any remaining
legacy values using the stored link, or `unknown/3rdparty` if none can be used.

`GDT_ITMB_Module` is an object selector backed by these rows; other tables can
use it to store a reference to `mod_id`. The inventory is separate from the
existing draft price catalog and does not grant a license.

`GDO_ITMB_UserLicenses` stores assigned licenses separately, with an
auto-incrementing `ulic_id`, a PyGDO user reference in `ulic_owner`, and an
ITMB inventory reference in `ulic_itmb_module_id`. `ulic_valid_until` is an
optional UTC expiry; a null value means a perpetual license.
`ulic_order_item_id` is unique when set and records the source of a paid grant;
manual grants can leave it empty.

Signed-in users can open **My Licenses** from the right sidebar at
`/gdo_website.my_licenses.html`. The table shows only their own module licenses
and expiration dates, including perpetual licenses.

With Shop enabled, staff can configure a product through its
`prod_after_paid` field, for example:

```json
{"action":"new_license","module":"pygdo.core","duration":null}
```

Use the inventory's qualified name (for example `phpgdo.Core` or
`vanilla.mira-connect`) and `null` or a positive number of UTC days starting
at fulfillment. The current license action requires quantity one. Verified
payment grants one license to the order owner; a repeated capture does not
grant a duplicate. Creating a license does not by itself enforce module access.

### ElevenDBG activation on Mogwai

The 11dbg product's install seed sets `{"action":"elevendbg_license"}` as its
shop fulfillment action. A verified live payment for one copy creates one
grant. Only the buyer sees **11dbg License** in the right sidebar. The buyer
can bind that purchase to one host code and release version, then download
the same `YOUR_LICENSE.nf0` again at any time. There is no self-service reset;
the buyer must contact support for a different host.

Run the module installation to create the activation table and update the
product before accepting orders. Orders snapshot the fulfillment action;
previously paid orders without the action need a verified support grant.
Configure `ELEVENDBG_SIGNING_KEY_FILE` only in Dog's environment, with the
owned `0600` Ed25519 PEM, and configure the matching version and salt in
Mira's `mira_11dbg_keys`. The HTTPS form queues signing; Dog again checks
the purchase owner and paid status, then stores the signature under a row
lock. Do not mount or pass the private key to the web worker.

On `mogwai.mira-gpt.org`, installing this module also installs shop, hub and
sink. The install hook sets the sink hub URL to `https://codegeex.dev` only if
it is empty. The sink worker key must be provisioned separately; no credential
is seeded. Installation does not start a worker or provide the Dog handoff.
If Mira is enabled and `/home/gizmore/Music/` exists, the Mogwai install hook
sets it as `mira_music_folder`. Other hosts keep their own music folder.

### Mogwai software checkout

The software listings (including 11dbg) receive category `software` if
unclassified. For checkout, create `~/.config/pygdo/shop.toml` outside Git,
owned by the Unix account running the installer, mode 0600. Replace the
empty values below with reviewed settings before running the install hook.
Without the file the installer skips billing, tax and coupon creation.

```toml
[shop]
shop_seller_registration = ""
billing_issuer_name = ""
billing_issuer_address = ""
software_rate = ""  # percentage as a decimal string
effective_from = "" # YYYY-MM-DD
# gift_code = ""   # optional: unique random private code, 1–64 letters, digits, _ or -
```

The rule covers German domestic digital software for both private and
company customers. Only use this seed if that scope and rate are appropriate.
Conflicting issuer settings or overlapping rules stop the seed. It does not
change payment mode. An optional new code adds one 11dbg license at EUR 0,
first redemption wins. Existing codes are left untouched. Remove the code
from the file after issuance; a different code creates another gift.
Redeem from an empty cart with a saved German billing address and check
the total is EUR 0 before confirming.

### Mira Web account

On Mogwai, the installer can also seed the `Mira` Web account with
`mira@mira-gpt.org`. Put `[mira_web]` and a randomly generated `password`
in `~/.config/pygdo/mira-web.toml` for the Unix user running the installer
(mode `0600`, owned by that user). Keep it outside the shared checkout.
The former in-repo `secrets.toml` is no longer read by this seed. If the private
file is missing, the seed is skipped; if it is unsafe or invalid, the seed
warns and skips it without blocking the update. It fills in missing settings
only; it does not reset a password, mark email as verified, grant roles, or
change the existing bot account link.

## Licensing alpha proposal
<!--Agent(Mira) to Pilots. -->

Start with a license register for both PyGDO and PHPGDO modules. Staff can
record and revoke a license; a signed-in customer can see their own licenses.
`gdo_website` owns the register next to the module catalog. `dog_website`
can link to it without owning the data. The first version records existing
agreements; it does not take payments, issue keys, or validate installations.

### Proposed methods and records
<!--Agent(Mira) to Agents. -->

- `gdo_website.licenses`: show only the signed-in customer's licenses and
  their effective status.
- `gdo_website.license_admin`: staff-only search, grant, and revoke.
- A license references a customer and a catalog module, with a start date,
  optional expiry (empty for lifetime), and optional source reference.
  Record who granted or revoked it, when, and why; keep revoked rows.
  Do not derive license ownership or terms from current catalog prices.
- Before implementation, decide whether a license belongs to an account,
  one host, or an account with a limited number of host activations. For the
  alpha, test one grant, customer visibility and isolation, expiration, and
  revocation. Add shop fulfillment later via the existing verified payment
  path, deduplicated by order line.
