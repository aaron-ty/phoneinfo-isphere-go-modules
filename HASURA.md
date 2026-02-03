
---

# Hasura in the Legacy Code: Function and Significance

## 1️⃣ What Hasura actually is

* **Hasura is a GraphQL engine**, not a database or business logic service.
* In this project, it acts as a **GraphQL proxy over a single table**: `rossvyaz_rossvyaz`.
* Hasura **does not store user data, logs, sessions, or auth information**.
* Its sole purpose is to provide a structured API for **phone-number metadata lookups**.

```.env
HASURA_ENDPOINT=http://hasura.hasura/v1/graphql
HASURA_ADMIN_SECRET=your_hasura_secret_here
```
---

## 2️⃣ What the code uses Hasura for

The legacy code queries `rossvyaz_rossvyaz` to retrieve:

| Field                               | Purpose                                              |
| ----------------------------------- | ---------------------------------------------------- |
| `operator`                          | Mobile carrier (MTS, Beeline, etc.)                  |
| `regions`                           | Geographic regions corresponding to the phone number |
| `regioncode`                        | Numeric region identifier                            |
| `phone_poolstart` & `phone_poolend` | Number ranges for validation and lookup              |

**Query logic:**

* The service parses a Russian phone number (`+7ABCXXXXXXX`).

  * `ABC` → region code
  * `XXXXXXX` → number
* It queries Hasura for the record where:

  ```
  abcdef = region code AND
  phone_poolstart <= number <= phone_poolend
  ```
* The response tells the service **which operator and region the number belongs to**.

---

## 3️⃣ Significance to the legacy system

* **Enrichment layer:** Hasura provides the metadata that other services rely on for validation, logging, or user enrichment.
* **Non-critical for core logic:** Business logic (auth, registration, scraping, worker components) does **not depend on Hasura** for execution—it only enriches the data.
* **No replacement for DB:** Removing Hasura breaks the enrichment step, but not the database or session handling.
* **Single point of truth for phone-region mapping:** Hasura centralizes this mapping in a **readable, structured API**, simplifying queries.
---

### **`rossvyaz_rossvyaz`**

This table contains Russian telecom metadata:

* number ranges
* operator names
* region data
* region codes

The service would:

1. Parse the incoming phone number into prefix + number.
2. Query the Hasura endpoint.
3. Match the prefix/range against `phone_poolstart` and `phone_poolend`.
4. Return operator + region.

That’s it.
No auth.
No sessions.
No business logic.

**Just enrichment.**

---

## **2. Why this table mattered**

Because the legacy service didn’t know anything about Russian mobile operators natively.

The ONLY place this intelligence lived was inside:

**`rossvyaz_rossvyaz` (via Hasura).**

Without that table:

* The system still parses the number.
* The system still runs.
* The system still responds.

But:

* You lose operator/region enrichment.
* You lose metadata accuracy.
* You lose geographic/intelligence features that other systems may rely on.

Enrichment is optional for functionality, but required for completeness.

---

## **3. What happens when `rossvyaz_rossvyaz` is unavailable**

The service will still work, but it will produce:

* No operator
* No region
* No telecom intelligence

That means:
* Any analytics relying on region/operator become useless.
* Validations based on range matching disappear.

The core logic (parsing, formatting, cleaning) still works 100%.
But the “smart” part of the system goes dark.

---

## **4. What we preserved in the refactored system**

### ✔ The refactored service **still supports Hasura** exactly as the old code did.

If you give it:

* the endpoint
* the admin secret
* the table

…you plug it in and enrichment immediately continues working.

No breaking changes.
No rewrites needed.
It will work exactly as it did before.

---

## **5. What I added (the safety net)**

I added **fallback logic**, which the legacy system never had.

### **Flow in the refactored system:**

1. Try to enrich using Hasura.
2. If Hasura responds → use enrichment.
3. If Hasura fails (missing endpoint, missing secret, server down, network issue)
   → **skip enrichment** and
   → **continue with the core parsing logic**.

This means:

* The service does **not crash** because of missing metadata.
* The system remains operational.
* Only enrichment is lost.
* You never block execution waiting on Hasura.

This is objectively a **more robust** architecture than the legacy version.

---

## **6. Why enrichment exists and how it complements parsing**

Parsing alone gives you:

* formatted number
* country code
* validity
* local pattern checks

Enrichment adds the part parsing can *never* give:

* operator
* region
* telecom number range
* geographic mapping
* metadata for analytics
* business rules (some systems require region/operator)

Enrichment transforms raw parsing into structured intelligence.

Parsing = “what the number is”
Enrichment = “what the number means”

---

## **7. Final summary for stakeholders**

Here’s the clear one-page truth they need:

---

### **Summary**

The legacy system used Hasura only for optional metadata enrichment via the `rossvyaz_rossvyaz` table. This table provides operator and region information for Russian phone numbers using number-range matching. It was never part of the core business logic, only an enrichment layer.

In the refactored system, the Hasura integration is fully preserved. If the client provides the endpoint and admin secret, enrichment continues to work without modification. If Hasura is unavailable or its data is missing, the service falls back to pure parsing and continues operating normally. The only loss is enrichment—not functionality.

This ensures backward compatibility with the legacy enrichment model while eliminating the legacy dependency risk. The system becomes more resilient while still supporting the full Hasura workflow when the data is available.

---
