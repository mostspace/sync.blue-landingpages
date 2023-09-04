# Setup database
apt-get install postgresql
su postgres
psql
create database sblandingpages2023;
create user sblandingpages2023;
alter role sblandingpages2023 with password 'XXX';


# Ideas
- /apps/
    - Must haves:
        - About sync.blue

    - Nice to haves:
        - Most popular
        - Filter by: 
            - app category
            - sync source
            - sync target
            - most popular
            - dev status

- /app/<slug>/
    - Must haves:
        - Step by step instructions

        - CTAs
        - App status
        - App categories/labels
        - About this app (app.long_description)
        - About sync.blue (auto description related to current app)
            - Synonyms: integration, addon, plugin, bridge, module
        - References
        - Reviews
        - Trust seals

    - Nice to haves:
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

- /sync/slug1/slug2/
    - AppApp Use cases
    - Technical features
    - Page title
    - Meta tags
    - Sitemap
    - Synonyms
        - Integration
        - Bridge
        - Connector
        - ...

- General:
    - Must haves:
        - Favicon

    - Should haves:
        - (Conversion tracking (LP -> Web -> App (trial -> paid)))
        - (Common app compatibility storage)

    - Nice to haves:
        - Glossary