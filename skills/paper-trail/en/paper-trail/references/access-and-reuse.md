# Access rules and reuse terms

Read this when the user asks about terms of service, copyright or reuse terms, or asks to change the access settings. Terms and laws differ by service and country and change over time, so tell the user to check the specific conditions in the current text of the service terms and laws concerned. When a legal judgment is needed, tell the user to have it checked by a legal professional.

## Terms for automated requests

- Search engines and websites set the scope of automated requests they allow through their terms of use and robots.txt. The scope differs by service and changes from time to time.
- The search in this skill sends automated requests to the web pages of search engines through the ddgs library. ddgs sends browser-style request details with each request, so keep the number of searches to the minimum the task needs. The script waits 2 seconds between search requests.
- When the first engine fails, the script leaves the engines in the exclusion list at the top of the script (`EXCLUDED_BACKENDS`) out of the fallback candidates, and when robots.txt is followed it checks each engine's search URL against robots.txt and uses only allowed engines. Adjust the exclusion list to the policy of the environment.
- For bulk collection or commercial services, tell the user to use channels with stated terms of use, such as the official APIs that search engines provide.

## robots.txt and the identifier

- robots.txt holds the rules a site operator asks automated collection programs (crawlers) to follow. Following them is the practice of respecting the operator's wishes.
- Following the robots.txt standard (RFC 9309), the script treats a 4xx status for the robots.txt request as no restrictions, and a server error or connection failure as full disallow.
- The identifier (User-Agent) tells site operators who sends the requests. Some sites require automated collection programs to send a unique identifier with contact details. Add contact details with the environment variable `PAPER_TRAIL_CONTACT`.

## When the user asks to change access settings

When the user asks to change the identifier, the robots.txt mode or the request interval, explain the following and then apply the requested settings.

- The items changed and their scope (all later requests in the same conversation)
- The collection list records the applied settings with each entry
- The user's collection policy, such as permission from the site operator or their organization's collection guidelines, is the basis for the settings
- With `--robots record`, URLs disallowed by robots.txt are also collected, and the collection list records "marked as disallowed for automated collection"

## Video platforms

The terms of video platforms may restrict automated access and downloads. This skill records only the metadata of video search results and, for captions and video, uses material that the user obtains through platform features.

## Reuse of collected material

- Copyright in collected documents, web page text and images stays with the rights holders. Keep collected files as reference copies for research. Check the terms of use of the original (copyright notice, Korea Open Government License type, Creative Commons license, etc.) before putting material in a report, redistributing it or using it commercially.
- State the source and the author when quoting, and limit quotations to the extent the purpose of quoting requires. The exact limits are set by each country's copyright law.
- The `--license-image` values for image search (Public, Share, ShareCommercially, Modify, ModifyCommercially, etc.) are the license filter conditions of the search engine. Even for filtered images, check the terms of use again against the license notice on the original page, because the filter result and the actual notice on the original page may differ.
- Terms of use for scholarly bibliographic data and for the full text of papers differ by data provider and by paper, so check the license of each original.
