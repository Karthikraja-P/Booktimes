# Stories collection

The homepage Explore all stories link opens `/stories`, implemented by `frontend/src/features/catalog/StoriesCollection.tsx`. The route in `frontend/src/app/stories/page.tsx` is a thin wrapper. Homepage and collection cards share `BookCard.tsx`.

The collection reads the existing catalogue API. It supports text search, multiple categories/languages/styles, exact child-age matching against each book's age range, ready-to-personalize availability, clear/reset, result counts and an empty state. Values in one checkbox group match any selected option; groups combine together. Filter and sort choices are encoded in URL query parameters and restored on refresh.

Sorting supports catalogue order (Recommended), title ascending/descending and minimum recommended age. When catalogue prices exist, maximum-price filtering and low/high price sorting become available. Prices are integer paise from the existing backend, displayed in INR. Unpriced books appear after priced books in both price sorts; applying a price budget excludes unpriced books. No sales/popularity ratings or missing prices are invented.

Desktop uses a sticky sidebar. On smaller screens a Filters button expands the controls. Book cards open the existing personalization wizard without leaving the collection, and saved-story access uses the existing customer session/account.

Verification: frontend typecheck/production build; browser checks of homepage navigation, combined categories, descending title sort, URL persistence across refresh, search with no matches/reset, age filtering, availability and entry into personalization. No backend deployment is needed for this frontend-only change.
