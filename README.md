# Update App Images
Create folder logo and add png file than use convert_png_to_webp_and_remove_bg.py than move webp file to main/staitc/img/app_logos commit and let pipeline run than upload webp file to corresponding app in admin


# Setup database
apt-get install postgresql
su postgres
psql
create database sblandingpages2023;
create user sblandingpages2023;
alter role sblandingpages2023 with password 'XXX';


# Ideas
- /apps/
    - Must haves: /

    - Nice to haves:
        - Most popular
        - Filter by: 
            - app category
            - sync source
            - sync target
            - most popular
            - dev status

- /app/<slug>/
    - Must haves: /

    - Nice to haves:
        - CTAs
        - Related app short description: auto-text for app + related_app
        - Step by step instructions
        - App categories/labels
        - About sync.blue (auto description related to current app)
            - Synonyms: integration, addon, plugin, bridge, module
        - References
        - Reviews
        - Trust seals
        - Syncable entities
        - Most popuplar integrations
        - Most popular for these audiences:
                - Construction
                - Logistics
                - Architects
                - IT consultants
        - Related content:
            - Similar apps
            - Blog articles
            - Help center articles
            - sb news articles
            - External listings
            - External news
        - Special /app keyword slugs:
            - /integrationen (module, apps, bridges, connectors,...)
            - /erfahrungen + /reviews
            - /login
            - /help
            - /support
            - /contact
            - /addressbook
            - /alternative
            - /compare/<app1>/<app2>/
            - /<competitor>
        - Explainer video (code 2 video)

- /sync/slug1/slug2/
    Must haves:
        - App long descriptions
            - App 1
            - App 2
        - Related other apps

    Nice to haves:
        - Popular syncs
        - Related...
            - sb News
            - Help Center articles
            - Blog articles
            - Public news articles
        - Technical features
        - Synonyms
            - Integration
            - Bridge
            - Connector
            - ...

- /use-case/ ("solution")

- /customer-audience/

- /customer-audience/use-case/

- General:
    - Must haves: /

    - Should haves:
        - Add high volume keywords everywhere
            - See sb-team keywords, ordered by search volumes
        - (Conversion tracking (LP -> Web -> App (trial -> paid)))
        - (Common app compatibility storage)
        - /alternative/<competitor>/
            - PieSync
            - Estos MetaDirectory
            - Mondago GoIntegrator
            - Adressbuch Importer

    - Nice to haves:
        - Glossary
            - Contact sync
            - Full sync
            - Incrmental sync