# Golden Pastures Beef — Where To Start

This is a full, working Django website: product pages, cart, checkout,
manual payment (PayPal / Cash App / Chime tags), order emails, and an
admin dashboard. Follow these steps in order.

## 1. Run it on your own computer first (before touching Railway)

You need Python 3.12 installed. Then, inside this folder:

```
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser      # create your own admin login
python manage.py seed_store           # loads sample products so the site isn't empty
python manage.py runserver
```
git add .
git commit -m "wire up contact email, payment proof warnings, and order proof indicator"
git push origin main

railway login
railway link

Open `http://127.0.0.1:8000/` in your browser. You should see the store.
Open `http://127.0.0.1:8000/manage/` to log in with the superuser you just
created — that's your **custom admin dashboard**: products, categories,
orders (with manual status control), payment methods, the announcement
bar, FAQ, site settings, and a contact-message inbox all live there.

There is also a plain Django admin at `/gpb-admin-django/` — you don't
need it for day-to-day work, it's just a technical fallback. Use `/manage/`
for everything.

Add a product to the cart, go through checkout, and confirm you get an
email printed in your terminal (it prints instead of actually sending,
until you add real email credentials — see step 3).

## 2. Replace the sample content with your real content

In `/manage/`:
- **Products** — edit or delete the sample items, add your real cuts, prices, and photos.
- **Payment Methods** — put in your real PayPal.me link, Cash App $cashtag, and Chime $cashtag. Untick "is active" on any method you don't want showing at checkout — it disappears from the live site instantly.
- **Announcement Bar** — edit the rotating messages (e.g. "Big Discounts Going on Now!"). The free-shipping line and the on/off switch for the whole bar live under **Site Settings**.
- **Site Settings** — set your free shipping threshold, contact email/phone/address, and the text shown on the "Our Company" and "Services and Cutting" pages.
- **FAQ** — add/edit the questions shown on the FAQ page.
- **Messages** — see contact form submissions from buyers here.

## 3. Set up real order emails

Right now emails just print to your terminal. To send real emails, get
SMTP credentials from a provider (Brevo works well, and you already have
an account from Vendopage) and add them as environment variables — see
`.env.example` for the exact names.

## 4. Push this to GitHub

Railway deploys from a GitHub repo, so:

```
git init
git add .
git commit -m "Initial Golden Pastures Beef site"
```

Create a new repo on GitHub and push this folder to it.

## 5. Deploy on Railway

1. Go to railway.app, "New Project" → "Deploy from GitHub repo" → pick this repo.
2. Add a **Postgres** plugin to the project (Railway sets `DATABASE_URL`
   automatically — you don't need to touch it).
3. In your web service's **Variables** tab, copy in everything from
   `.env.example`, filling in real values (a random `SECRET_KEY`, your
   real domain, your SMTP credentials).
4. Railway will build and deploy automatically. The `Procfile` already
   tells it to run migrations and start the server correctly.
5. Once it's live on the `*.up.railway.app` URL Railway gives you, go to
   your domain registrar for goldenpasturesbeef.com and point it at
   Railway (Railway's dashboard has a "Custom Domain" button under
   Settings that shows you the exact DNS records to add).

## 6. Go live

Once the domain is pointed and working, share the link. Orders will start
coming into your `gpb-admin/` dashboard as "Awaiting payment
confirmation." Check your PayPal/Cash App/Chime for the incoming payment,
then select the order in the admin and use the **"Mark payment
confirmed"** action — this emails the customer automatically. Do the same
with **"Mark shipped"** once it's on its way.

## Notes

- No customer accounts or login — anyone can shop and check out as a guest, exactly as you wanted.
- Nothing in this project touches card numbers — every payment method is a manual tag/handle the customer pays outside the site.
- Your admin dashboard is at `/manage/` — fully custom, not the default Django admin look.
