# Job Bank hiring signals

Job Bank can help a human reviewer notice which local employers recently advertised a role. A posting shows that a role was advertised. It does not prove a new hire, an open role today, expansion, financing need, or interest in outsourcing.

## Source access

Use a manual reference only when the applicable terms permit the access and intended use. [Job Bank’s employer terms](https://www.jobbank.gc.ca/termsofuseemployer) and [job-seeker terms](https://www.jobbank.gc.ca/termsofuseseeker) prohibit automated access. Do not point Hermes, a browser agent, crawler, automated query, or scheduled job at Job Bank, or use a mirror or proxy to bypass those restrictions. The [Job Bank network page](https://www.jobbank.gc.ca/network) describes an XML feed for approved job boards; do not treat that as permission for commercial lead generation. If permission for the intended use is unclear, use the employer’s own careers page, dated project announcement, or a source that expressly permits the intended use instead. Do not collect recruiter/applicant details or repurpose application channels for sales.

## Review steps

1. Start with a known company from the website or finance pipeline. Match employer name, municipality and corporate website; do not confuse a recruiter, franchisee, staffing client, or similarly named firm with the actual employer.
2. If authorized, record only the source URL, employer and municipality, role, posting ID when shown, posted and checked dates, and whether it was active, closed, or unknown at review. Do not copy full ads. If dated evidence is missing, stale, or from a search snippet only, do not call it current; corroborate with the employer or an authorized source.
3. Deduplicate by employer and posting ID; treat mirrors, translations, extensions, and likely reposts as one signal unless a genuinely different role, location, or documented opening is confirmed. Do not infer multiple hires from multiple URLs.
4. Record what is known and a question for human review. Classify as `historical`, `hiring_observed`, or `expansion_corroborated`. The last status requires independent evidence of a new location, crew, capacity, or awarded work; a job ad alone is not enough.
5. Keep commercial outcomes separate:
   - **CommercialKonnect:** Consider financing discovery only when there is a plausible, specific use of funds. Confirm purpose and timing with the owner. No lender referral without recipient-specific permission.
   - **KlickSmartAI:** If the job suggests a process the business wants to improve, note a potential service angle separately. A marketing or customer service job is not authorization to contact, and does not prove they want an agency.
   - **GMB audit:** Never change website, GBP, visibility, or financing eligibility scores based on a posting.

**Synthetic example:** A Surrey contractor advertises a drywall installer. Ask, “Is this to replace someone or to staff a new project?” If there is signed work, ask whether materials or labour are due before the first draw. Until the owner confirms a purpose and timing, keep it as research, not a financing lead.

This is an operator workflow. No fetcher, scheduled searches, automated outreach, or CRM writes are included. Keep real prospect evidence in approved private storage, not in this repository.
